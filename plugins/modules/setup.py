#!/usr/bin/python

# Copyright: (c) 2026, Nils Ost <home@nijos.de>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
from __future__ import absolute_import, division, print_function


__metaclass__ = type

try:
    import requests
except ImportError:
    raise ImportError(
        "The 'requests' Python module is required. Run 'pip install requests' to install it.",
    )

from ansible.module_utils.basic import AnsibleModule


DOCUMENTATION = r"""
---
module: setup

author: Nils Ost (@nils-ost)

version_added: "1.0.0"

short_description: fetch npm API token (login)

description:
    - Unifi Network Appication
    - For other Nginx Proxy Manager endpoints a valid token is required,
    - this modules executes a login on an npm instance and returns the corresponding token

options:
    host:
        description:
            - host (-address) of UNA API endpoint
        required: true
        type: str
    port:
        description:
            - host-port of UNA API (management) endpoint
        required: false
        type: int
        default: 8443
    admin_user:
        description:
            - username to be configured as admin
        required: true
        type: str
    admin_email:
        description:
            - email address to be configured for admin
        required: true
        type: str
    admin_password:
        description:
            - password to be configured for admin
        required: true
        type: str
    network_name:
        description:
            - how your UNA instance should be named
        required: true
        type: str
    country_code:
        description:
            - the code representing your country to be configured
            - a full list of all available options can be found in the collection documentation
            - the default value (276) is for Germany
        required: false
        type: int
        default: 276
    timezone:
        description:
            - your timezone to be configured
        required: false
        type: str
        default: Europe/Berlin
    autobackup:
        description:
            - if autobackups should be enabled
        required: false
        type: bool
        default: true
    enable_ssh:
        description:
            - if ssh user should be created for admin
        required: false
        type: bool
        default: false
"""

EXAMPLES = r"""
# minimal setup
- name: initial configuration
  nils_ost.unifinetworkapplication.setup:
    host: "{{ ansible_host }}"
    admin_user: "admin"
    admin_email: "admin@some.domain"
    admin_password: "yourSecre1Pas!word"
    network_name: "some.domain"
    autobackup: False
  delegate_to: localhost

# if you are in the UK
- name: initial configuration
  nils_ost.unifinetworkapplication.setup:
    host: "{{ ansible_host }}"
    admin_user: "admin"
    admin_email: "admin@some.domain"
    admin_password: "yourSecre1Pas!word"
    network_name: "some.domain"
    country_code: 826
    timezone: Europe/London
  delegate_to: localhost
"""

RETURN = r"""
"""


def run_module():
    # define available arguments/parameters a user can pass to the module
    module_args = dict(
        host=dict(type="str", required=True),
        port=dict(type="int", required=False, default=8443),
        admin_user=dict(type="str", required=True),
        admin_email=dict(type="str", required=True),
        admin_password=dict(type="str", required=True, no_log=True),
        network_name=dict(type="str", required=True),
        country_code=dict(type="int", required=False, default=276),
        timezone=dict(type="str", required=False, default="Europe/Berlin"),
        autobackup=dict(type="bool", required=False, default=True),
        enable_ssh=dict(type="bool", required=False, default=False),
    )

    result = dict(
        changed=False,
    )

    module = AnsibleModule(
        argument_spec=module_args,
        supports_check_mode=True,
    )

    try:
        result["url"] = f"https://{module.params['host']}:{module.params['port']}"

        s = requests.Session()
        s.verify = False

        # check if setup needs to be done
        response = s.get(result["url"] + "/", allow_redirects=False)
        if not response.headers.get("Location", "").startswith("/setup"):
            module.exit_json(msg="setup already done", **result)

        # verify country_code
        valid_country_codes = list()
        for country in (
            s.get(result["url"] + "/api/stat/ccode").json().get("data", list())
        ):
            valid_country_codes.append(country.get("code", ""))
        if str(module.params["country_code"]) not in valid_country_codes:
            module.fail_json(
                msg=f"country_code '{module.params['country_code']}' is invalid",
                **result,
            )

        # verify timezone
        valid_timezones = list()
        for timezone in s.get(result["url"] + "/v2/api/timezones").json():
            valid_timezones.append(timezone.get("timezone", ""))
        if str(module.params["timezone"]) not in valid_timezones:
            module.fail_json(
                msg=f"timezone '{module.params['timezone']}' is invalid",
                **result,
            )

        if module.check_mode:
            module.exit_json(msg="would now execute setup", **result)

        s.headers["Content-Type"] = "application/json"
        result["changed"] = True

        # create admin
        data = dict(
            cmd="add-default-admin",
            name=module.params["admin_user"],
            email=module.params["admin_email"],
            x_password=module.params["admin_password"],
        )
        response = s.post(result["url"] + "/api/cmd/sitemgr", json=data)
        if not response.status_code == 200:
            module.fail_json(msg=f"create admin failed: {response.text}", **result)

        # set network name
        data = dict(
            name=module.params["network_name"],
        )
        response = s.post(result["url"] + "/api/set/setting/super_identity", json=data)
        if not response.status_code == 200:
            module.fail_json(msg=f"set network name failed: {response.text}", **result)

        # set country
        data = dict(
            code=module.params["country_code"],
        )
        response = s.post(result["url"] + "/api/set/setting/country", json=data)
        if not response.status_code == 200:
            module.fail_json(msg=f"set country failed: {response.text}", **result)

        # set locale
        data = dict(
            timezone=module.params["timezone"],
        )
        response = s.post(result["url"] + "/api/set/setting/locale", json=data)
        if not response.status_code == 200:
            module.fail_json(msg=f"set locale failed: {response.text}", **result)

        # configure backup
        data = dict(
            autobackup_enabled=module.params["autobackup"],
            backup_to_cloud_enabled=module.params["autobackup"],
        )
        response = s.post(result["url"] + "/api/set/setting/super_mgmt", json=data)
        if not response.status_code == 200:
            module.fail_json(msg=f"configure backup failed: {response.text}", **result)

        # create ssh user
        if module.params["enable_ssh"]:
            data = dict(
                x_ssh_username=module.params["admin_user"],
                x_ssh_password=module.params["admin_password"],
            )
            response = s.post(result["url"] + "/api/set/setting/mgmt", json=data)
            if not response.status_code == 200:
                module.fail_json(
                    msg=f"create ssh user failed: {response.text}",
                    **result,
                )

        # complete install
        data = dict(
            cmd="set-installed",
        )
        response = s.post(result["url"] + "/api/cmd/system", json=data)
        if not response.status_code == 200:
            module.fail_json(msg=f"complete install failed: {response.text}", **result)

        module.exit_json(msg="finished setup", **result)

    except Exception as e:
        module.fail_json(msg=f"Error: {e}", **result)


if __name__ == "__main__":
    run_module()
