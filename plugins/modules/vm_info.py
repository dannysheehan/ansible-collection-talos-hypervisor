#!/usr/bin/python
# SPDX-License-Identifier: Apache-2.0
"""Read a single Talos host's native guest status resources."""
import subprocess

import yaml
from ansible.module_utils.basic import AnsibleModule

DOCUMENTATION = r'''
---
module: vm_info
short_description: List native VM power states and readiness on one Talos host
description:
  - Runs talosctl on the execution host and returns selected status fields.
  - Use a local connection so credentials stay on the controller.
version_added: "0.1.0"
author: Danny Sheehan (@dannysheehan)
options:
  node:
    description: IP address or hostname of a single Talos Hypervisor host.
    type: str
    required: true
  talosctl:
    description: Path to a trusted talosctl binary.
    type: path
    required: true
  talosconfig:
    description: Path to the client configuration on the controller.
    type: path
    required: true
requirements:
  - PyYAML
  - talosctl 1.15
'''
EXAMPLES = r'''
- name: Inspect the hypervisor
  ftmon.talos_hypervisor.vm_info:
    node: 192.0.2.10
    talosctl: /opt/talos/bin/talosctl
    talosconfig: /secure/talosconfig
'''
RETURN = r'''
vms:
  description: Name, power state and stage of each VM.
  type: list
  elements: dict
  returned: success
  sample: [{name: web, power: running, stage: ready}]
'''


def parse_status(text):
    guests = []
    for item in yaml.safe_load_all(text):
        if not isinstance(item, dict) or not isinstance(item.get("spec"), dict):
            raise ValueError("Invalid resource")
        spec = item["spec"]
        name = item["metadata"]["id"]
        if not isinstance(name, str) or not name:
            raise ValueError("Invalid name")
        guests.append(dict(name=name, power=spec.get("powerState", "unknown"),
                           stage=spec.get("stage", "unknown")))
    return guests


def main():
    module = AnsibleModule(argument_spec=dict(
        node=dict(type="str", required=True),
        talosctl=dict(type="path", required=True),
        talosconfig=dict(type="path", required=True),
    ), supports_check_mode=True)
    p = module.params
    if not p["node"].strip() or "," in p["node"]:
        module.fail_json(msg="Choose one host")
    args = [p["talosctl"], "--talosconfig", p["talosconfig"], "--nodes", p["node"],
            "get", "virtualmachinestatuses", "-o", "yaml"]
    try:
        result = subprocess.run(args, capture_output=True, text=True, check=True, timeout=30)
        guests = parse_status(result.stdout)
    except (subprocess.SubprocessError, OSError, ValueError, TypeError, KeyError, yaml.YAMLError):
        module.fail_json(msg="Cannot read VM status. Check the Talos client, host and credentials.")
    module.exit_json(changed=False, vms=guests)


if __name__ == "__main__":
    main()
