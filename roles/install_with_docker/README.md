# nils_ost.unifinetworkapplication.install_with_docker

**installs Unifi Network Application within docker**

Version added: 1.0.0

- [Synopsis](#synopsis)
- [Role Variables](#role-variables)
- [Example](#example)


## Synopsis

A role for installing Unifi Network Application as a docker container with the help of compose.

This role mainly just creates the compose directory, places the compose-file and executes `docker compose up`.
It requires docker to be already installed on target system, including the compose plugin.
You might want to take a look at [geerlingguy.docker](https://github.com/geerlingguy/ansible-role-docker) to install docker on your system.


## Role Variables

| Variable         | Type | Default                        | Comment                                                       |
| ---------------- | ---- | ------------------------------ | ------------------------------------------------------------- |
| una_compose_dir  | str  | /opt/unifinetworkapplication   | location where compose-file and volume directorys are created |
| una_auto_upgrade | bool | false                          | whether container image is updated on role run or not         |
| una_port         | int  | 8443                           | port to be used for web and API communication                 |
| una_timezone     | str  | Europe/Berlin                  | timezone to be set for container                              |


## Example

`group_vars/una.yml`

```yaml
---
una_compose_dir: "/opt/services/una"
una_port: 8444
```
