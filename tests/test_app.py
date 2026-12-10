import importlib.util, os, pathlib, tempfile, unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]
_IMPORT_DATA=tempfile.TemporaryDirectory()
os.environ["XDG_CONFIG_HOME"]=_IMPORT_DATA.name
spec=importlib.util.spec_from_file_location("dm32_app", ROOT/"backend"/"app.py")
app=importlib.util.module_from_spec(spec); spec.loader.exec_module(app)

class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.old=os.environ.get("DM32_MMDVM_CONFIG"); os.environ["DM32_MMDVM_CONFIG"]=str(pathlib.Path(self.tmp.name)/"host.ini")
    def tearDown(self):
        if self.old is None: os.environ.pop("DM32_MMDVM_CONFIG",None)
        else: os.environ["DM32_MMDVM_CONFIG"]=self.old
        self.tmp.cleanup()
    def valid(self):
        c=app.read_config(); c["General"].update(Callsign="LU1ABC",Id="7220001"); c["Modem"].update(RXFrequency="438800000",TXFrequency="438800000",UARTPort="/dev/ttyUSB0"); return c
    def test_frequency_must_be_simplex(self):
        c=self.valid(); c["Modem"]["TXFrequency"]="439000000"
        self.assertTrue(any("simplex" in x for x in app.validate(c)))
    def test_color_code_bounds(self):
        c=self.valid(); c["DMR"]["ColorCode"]="16"
        self.assertTrue(any("Color Code" in x for x in app.validate(c)))
    def test_brandmeister_secret_not_supported_by_verified_parser(self):
        c=self.valid(); c["DMR Network"].update(Enable="1",GatewayAddress="master.example",GatewayPort="62031")
        self.assertEqual(app.validate(c),[])
        self.assertNotIn("Password",app.read_config().get("DMR Network",{}))
    def test_ini_case_is_preserved_and_backup_created(self):
        c=self.valid(); app.write_config(c); p=app.cfg_path(); first=p.read_text()
        self.assertIn("Callsign = LU1ABC",first); self.assertIn("UARTSpeed = 115200",first)
        c["General"]["Callsign"]="LU2XYZ"; app.write_config(c)
        self.assertTrue(list(p.parent.glob(p.name+".bak-*")))
    def test_secret_redaction(self):
        app.event("Password=do-not-log", "mmdvmhost")
        self.assertNotIn("do-not-log", app.EVENTS[-1]["message"])
        self.assertIn("[oculta]",app.EVENTS[-1]["message"])
    def test_cross_platform_serial_ports_accepted(self):
        for port in ("COM3", "COM12", "/dev/ttyUSB0", "/dev/cu.usbserial-0001"):
            c=self.valid(); c["Modem"]["UARTPort"]=port
            self.assertEqual(app.validate(c),[], f"Failed for {port}")
    def test_multiprotocol_sections_written(self):
        c=self.valid()
        c["M17"]["Enable"]="1"; c["System Fusion"]["Enable"]="1"; c["D-Star"]["Enable"]="1"
        app.write_config(c)
        saved=app.read_config()
        self.assertEqual(saved["M17"]["Enable"],"1")
        self.assertEqual(saved["System Fusion"]["Enable"],"1")
        self.assertEqual(saved["D-Star"]["Enable"],"1")
    def test_event_metadata_parsing(self):
        app.event("DMR Slot 2, received RF voice header from LU1ABC to TG 722", "mmdvmhost")
        ev=app.EVENTS[-1]
        self.assertEqual(ev["protocol"],"DMR")
        self.assertIn("TS2",ev["detail"])

if __name__=="__main__": unittest.main()
