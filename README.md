# Talos Hypervisor for Ansible

Read the power state and readiness of native Talos VMs from your workstation.
This independent community collection is unaffiliated with Sidero Labs.

**Development status** — `ftmon.talos_hypervisor.vm_info` is read-only. VM
creation, power actions and retirement are planned. The collection has
not been published to Galaxy. The version in `galaxy.yml` is for local builds.

## Try the inventory playbook

Use a controller with Ansible Core, PyYAML, talosctl 1.15 and an existing
Talos client configuration. Run from this checkout. Substitute a real
hypervisor address and trusted local paths.

```sh
ansible-galaxy collection build
ansible-galaxy collection install ./ftmon-talos_hypervisor-0.1.0.tar.gz
export TALOS_NODE=192.0.2.10
export TALOSCTL=/opt/talos/bin/talosctl
export TALOSCONFIG=/secure/talosconfig
ansible-playbook -i localhost, examples/inventory.yml --check
```

The module runs on localhost. It returns a list of names, power states and
stages. An empty list means the query succeeded with no guests. A failed
request fails the task. No SSH session to the guest is required.

## Development

Run `python3 -m unittest discover -s tests -v` with Ansible Core installed.
Tests use synthetic status documents. See the [roadmap](docs/roadmap.md),
[contributing guide](CONTRIBUTING.md) and [security policy](SECURITY.md).

Licensed under [Apache 2.0](LICENSE).
