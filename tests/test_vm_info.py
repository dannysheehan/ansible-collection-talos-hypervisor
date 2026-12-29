import unittest
from unittest.mock import patch
from plugins.modules import vm_info


class Inventory(unittest.TestCase):
    def test_empty_and_multiple(self):
        self.assertEqual(vm_info.parse_status(""), [])
        rows = vm_info.parse_status("""metadata: {id: web}
spec: {powerState: running, stage: ready, extra: private}
---
metadata: {id: build}
spec: {powerState: stopped}
""")
        self.assertEqual(rows, [dict(name="web", power="running", stage="ready"),
                                dict(name="build", power="stopped", stage="unknown")])

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            vm_info.parse_status("unexpected: response")

    @patch.object(vm_info, "AnsibleModule")
    @patch.object(vm_info.subprocess, "run", side_effect=OSError("sensitive error"))
    def test_client_failure(self, run, module):
        m = module.return_value
        m.params = dict(node="192.0.2.10", talosctl="/bin/client", talosconfig="/secure/config")
        m.fail_json.side_effect = SystemExit
        with self.assertRaises(SystemExit):
            vm_info.main()
        self.assertNotIn("sensitive", str(m.fail_json.call_args))
        m.exit_json.assert_not_called()
