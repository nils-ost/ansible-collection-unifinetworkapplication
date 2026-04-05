# Ansible Collection - nils_ost.unifinetworkapplication

This repository contains the `nils_ost.unifinetworkapplication` Ansible Collection. For installing and initial configuration of a Unifi Network Application instance.

<!--start requires_ansible-->
## Ansible version compatibility

This collection has been tested against following Ansible versions: **>=2.13.9**.

For collections that support Ansible 2.9, please ensure you update your `network_os` to use the
fully qualified collection name (for example, `cisco.ios.ios`).
Plugins and modules within a collection may be tested with only specific Ansible versions.
A collection may contain metadata that identifies these versions.
PEP440 is the schema used to describe the versions of Ansible.
<!--end requires_ansible-->

## External requirements

  * python:
    * requests *>=2.32.5*

As this collection is intended to do it's dependend module calls `delegate_to: localhost` it's enough to apply the following installs on the ansible-controller.

```
pip install requests
```

## Included content

<!--start collection content-->
### Modules
Name | Description
--- | ---
[nils_ost.unifinetworkapplication.inform_host](https://github.com/nils-ost/ansible-collection-unifinetworkapplication/blob/main/docs/nils_ost.unifinetworkapplication.inform_host_module.rst)|override inform_host for device adoption
[nils_ost.unifinetworkapplication.login](https://github.com/nils-ost/ansible-collection-unifinetworkapplication/blob/main/docs/nils_ost.unifinetworkapplication.login_module.rst)|create una API session (login)
[nils_ost.unifinetworkapplication.setup](https://github.com/nils-ost/ansible-collection-unifinetworkapplication/blob/main/docs/nils_ost.unifinetworkapplication.setup_module.rst)|fetch npm API token (login)

<!--end collection content-->

### Roles

Name | Description
--- | ---
[nils_ost.unifinetworkapplication.install_with_docker](https://github.com/nils-ost/ansible-collection-unifinetworkapplication/blob/main/roles/install_with_docker/README.md)|installs Unifi Network Application within docker
[nils_ost.unifinetworkapplication.configure](https://github.com/nils-ost/ansible-collection-unifinetworkapplication/blob/main/roles/configure/README.md)|configures basic Unifi Network Application features

## Using this collection

```bash
ansible-galaxy collection install nils_ost.unifinetworkapplication
```

You can also include it in a `requirements.yml` file and install it via
`ansible-galaxy collection install -r requirements.yml` using the format:

```yaml
collections:
  - name: nils_ost.unifinetworkapplication
```

To upgrade the collection to the latest available version, run the following
command:

```bash
ansible-galaxy collection install nils_ost.unifinetworkapplication --upgrade
```

You can also install a specific version of the collection, for example, if you
need to downgrade when something is broken in the latest version (please report
an issue in this repository). Use the following syntax where `X.Y.Z` can be any
[available version](https://galaxy.ansible.com/nils_ost/unifinetworkapplication):

```bash
ansible-galaxy collection install nils_ost.unifinetworkapplication:==X.Y.Z
```

See
[Ansible Using Collections](https://docs.ansible.com/ansible/latest/user_guide/collections_using.html)
for more details.

## Release notes

See the
[changelog](CHANGELOG.md).

## Roadmap

This collection is mainly intended to be used by myself. Therefor I'm just developing the stuff I need for my current projects on a irregular basis.
The main focus of this collection is to do the initial setup of Application, and from then on execute the deeper configuration by hand.
This is caused by the fact, that I use UNA just for managing Unifi Network AccesPoints, provision them with WiFi SSIDs and VLANs...

## Licensing

GNU General Public License v3.0 or later.

See [LICENSE](LICENSE) to see the full text.
