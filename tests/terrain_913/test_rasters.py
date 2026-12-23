"""Mosaïques fictives sur une grille native 256 m / 50 cm."""
from contextlib import closing
from pathlib import Path
import hashlib
import sqlite3
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from osgeo import gdal, osr
from qgis.core import (QgsApplication, QgsColorRampShader, QgsProject, QgsRasterLayer,
                       QgsRasterRange, QgsRasterShader, QgsSingleBandPseudoColorRenderer)
from qgis.PyQt.QtGui import QColor
from gemapi_qgis.terrain import rasters
from gemapi_qgis.terrain.data import PROJECT, STORE
from gemapi_qgis.terrain.package import entries, open_return
from gemapi_qgis.terrain.scope import Selection

X, Y = 850000, 6500000


def create_tile(path, x, y, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    crs = osr.SpatialReference()
    crs.ImportFromEPSG(2154)
    dataset = gdal.GetDriverByName('GTiff').Create(str(path), 512, 512, 1, gdal.GDT_Float32)
    dataset.SetGeoTransform((x, .5, 0, y, 0, -.5))
    dataset.SetProjection(crs.ExportToWkt())
    band = dataset.GetRasterBand(1)
    band.SetNoDataValue(-9999)
    band.Fill(value)
    dataset = None
    return path


def mosaic(path, tiles, **kwargs):
    dataset = gdal.BuildVRT(str(path), [str(tile) for tile in tiles], **kwargs)
    if dataset is None:
        raise ValueError('Échec de construction de la fixture raster.')
    dataset = None
    return path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Rasters(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QgsApplication.instance() or QgsApplication([], False)
        cls.app.initQgis()

    def setUp(self):
        self.folder = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.library = self.folder / 'Bibliothèque échantillon'
        self.tiles = [create_tile(self.library / ('partie A' if i < 2 else 'partie B' if i < 4 else 'partie C') / f'tuile {i%2}.tif',
                                  X+256*i, Y, 110+i) for i in range(6)]
        # Deux répertoires possèdent des noms de tuiles identiques ; les indices 4-5
        # appartiennent à une bibliothèque séparée pour conserver six fichiers.
        self.first = mosaic(self.library / 'A.vrt', self.tiles[:4])
        self.second = mosaic(self.library / 'B.vrt', self.tiles[1:4], outputBounds=(X+280,Y-200,X+1000,Y-20))
        self.db = self.enterContext(closing(sqlite3.connect(':memory:')))
        self.db.enable_load_extension(True)
        self.db.load_extension('mod_spatialite')
        self.db.enable_load_extension(False)
        for table in ('systemes', 'ah'):
            self.db.execute(f'CREATE TABLE {table}(id TEXT, designation TEXT, geom BLOB)')
        self.db.execute("CREATE TABLE v_liens_patrimoine(parent_famille,parent_id,famille,objet_id)")
        self.db.execute("INSERT INTO systemes VALUES('s','SE multipartie',GeomFromText(?,2154))", (
            f'MULTIPOLYGON((({X+10} {Y-40},{X+200} {Y-40},{X+200} {Y-80},{X+10} {Y-80},{X+10} {Y-40})),'
            f'(({X+800} {Y-40},{X+900} {Y-40},{X+900} {Y-80},{X+800} {Y-80},{X+800} {Y-40})))',))
        self.db.execute("INSERT INTO systemes VALUES('n','SE sans emprise',NULL)")
        self.db.execute("INSERT INTO ah VALUES('a','AH fictif',GeomFromText(?,2154))", (
            f'MULTIPOLYGON((({X+260} {Y-40},{X+300} {Y-40},{X+300} {Y-80},{X+260} {Y-80},{X+260} {Y-40})))',))

    def plan(self, keys, requests, buffer=0):
        selection = Selection(objects=keys, descendants=False)
        return rasters.analyse(self.db, selection, SimpleNamespace(selected=set(keys)), 2154, requests, buffer)

    def test_selection_dedup_portabilite(self):
        source = QgsRasterLayer(str(self.first), 'MNT principal', 'gdal')
        colors = QgsColorRampShader(100, 140)
        colors.setColorRampItemList([QgsColorRampShader.ColorRampItem(100, QColor("#102060"), "100"),
                                     QgsColorRampShader.ColorRampItem(140, QColor("#e6bc20"), "140")])
        shader = QgsRasterShader(100, 140)
        shader.setRasterShaderFunction(colors)
        renderer = QgsSingleBandPseudoColorRenderer(source.dataProvider(), 1, shader)
        renderer.setClassificationMin(100)
        renderer.setClassificationMax(140)
        renderer.setOpacity(.65)
        source.setRenderer(renderer)
        source.dataProvider().setUserNoDataValue(1, [QgsRasterRange(120,121)])
        requests = (rasters.snapshot(source), rasters.Request(self.second, 'MNT recadré'))
        plan = self.plan((('systemes','s'),), requests)
        self.assertEqual({tile.path for tile in plan.tiles}, {self.tiles[0], self.tiles[3]})
        self.assertEqual(len(plan.layers), 2)
        self.assertEqual(plan, self.plan((('systemes','s'),), requests))
        self.assertIn('patrimoine partiellement couvert', self.plan((('ah','a'),), (requests[1],), 25).summary())  # second VRT is cropped
        destination = self.folder / 'Mission déplacée é'
        destination.mkdir()
        rasters.materialize(destination, plan)
        expected = [sha(tile.path) for tile in plan.tiles]
        for item, digest in zip(plan.tiles, expected):
            self.assertEqual(sha(destination/'rasters/tiles'/item.name), digest)
        old = gdal.Open(str(self.first)); data = old.ReadAsArray(); old = None
        source = None
        self.library.rename(self.folder/'bibliothèque indisponible')
        project = QgsProject()
        rasters.add_to_project(project, project.layerTreeRoot(), destination, plan.layers)
        layer, = project.mapLayersByName('MNT principal')
        self.assertEqual(layer.renderer().opacity(), .65)
        self.assertEqual(layer.renderer().type(), "singlebandpseudocolor")
        self.assertEqual([(i.value,i.color.name()) for i in layer.renderer().shader().rasterShaderFunction().colorRampItemList()],
                         [(100.0,"#102060"), (140.0,"#e6bc20")])
        self.assertEqual([(r.min(),r.max()) for r in layer.dataProvider().userNoDataValues(1)], [(120,121)])
        raster = gdal.Open(str(destination/'rasters'/plan.layers[0].file))
        actual = raster.ReadAsArray()
        self.assertEqual(raster.GetGeoTransform(), (X,.5,0,Y,0,-.5))
        self.assertEqual(raster.GetRasterBand(1).GetNoDataValue(), -9999)
        self.assertTrue((actual[:, :512] == data[:, :512]).all())
        self.assertTrue((actual[:, 1536:] == data[:, 1536:]).all())
        self.assertTrue((actual[:, 512:1536] == -9999).all())
        self.assertTrue(all(Path(p).is_relative_to(destination) for p in raster.GetFileList()))
        project.clear()

    def test_couverture_tampon_absence(self):
        requests = (rasters.Request(self.first,'MNT'),)
        self.assertIn('patrimoine et tampon couverts', self.plan((('ah','a'),), requests).summary())
        buffered = self.plan((('ah','a'),), requests, 25)
        self.assertEqual({tile.path for tile in buffered.tiles}, {self.tiles[0],self.tiles[1]})
        self.assertIn('Aucune géométrie exploitable', self.plan((('systemes','n'),), requests).summary())
        self.tiles[0].unlink()
        partial = self.plan((('systemes','s'),), requests)
        self.assertIn('patrimoine partiellement couvert', partial.summary())
        self.assertIn('1 manquante', partial.summary())
        self.tiles[3].unlink()
        absent = self.plan((('systemes','s'),), requests)
        self.assertFalse(absent.layers)
        self.assertFalse(absent.tiles)

    def test_geotiff_et_vrt_non_pris_en_charge(self):
        full = self.plan((('ah','a'),), (rasters.Request(self.tiles[1], 'TIFF'),))
        self.assertEqual(len(full.tiles),1)
        self.assertIn('copie intégrale', full.summary())
        auxiliary = Path(str(self.tiles[1]) + '.aux.xml')
        auxiliary.write_text('<PAMDataset><PAMRasterBand band="1"><Metadata>'
                             '<MDI key="STATISTICS_MINIMUM">111</MDI></Metadata></PAMRasterBand></PAMDataset>')
        self.assertEqual(full, self.plan((('ah','a'),), (rasters.Request(self.tiles[1], 'TIFF'),)))
        auxiliary.write_text('<PAMDataset><PAMRasterBand band="1"><NoDataValue>111</NoDataValue>'
                             '</PAMRasterBand></PAMDataset>')
        self.assertFalse(self.plan((('ah','a'),), (rasters.Request(self.tiles[1], 'TIFF'),)).layers)
        auxiliary.unlink()
        root = ET.parse(self.first).getroot()
        ET.SubElement(root.find('VRTRasterBand'), 'PixelFunctionCode').text = 'code externe'
        unsafe = self.library/'incompatible.vrt';ET.ElementTree(root).write(unsafe, encoding='utf-8')
        result = self.plan((('ah','a'),), (rasters.Request(unsafe,'incompatible'),))
        self.assertFalse(result.layers)
        self.assertIn('non prise en charge', result.summary())
        unsafe.write_text('<!DOCTYPE VRTDataset [<!ENTITY externe SYSTEM "file:///inexistant">]><VRTDataset/>')
        self.assertIn('XML externe interdite', self.plan((('ah','a'),), (rasters.Request(unsafe,'XML'),)).summary())

    def test_retour_raster_ignore_et_chemins(self):
        archive = self.folder/'retour.zip'
        for bad in (None, 'rasters/../ailleurs.tif', 'rasters/tiles/autre.tif', 'rasters/tiles/TUILE-000001.TIF'):
            with ZipFile(archive,'w') as package:
                package.writestr(STORE,b'fiche')
                package.writestr(PROJECT+'.qgz',b'projet')
                package.writestr('rasters/raster-000001.vrt', b'VRT volontairement non lu')
                package.writestr('rasters/tiles/tuile-000001.tif',b'tuile')
                package.writestr('rasters/raster-000001.vrt.aux.xml',b'statistiques')
                if bad:
                    package.writestr(bad,b'non autorise')
            if bad:
                with ZipFile(archive) as package, self.assertRaises(ValueError):
                    list(entries(package))
            else:
                with open_return(archive) as returned:
                    self.assertEqual({p.name for p in returned.iterdir()}, {STORE,PROJECT+'.qgz'})
