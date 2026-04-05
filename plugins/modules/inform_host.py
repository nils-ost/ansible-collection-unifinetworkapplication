#!/usr/bin/python

# Copyright: (c) 2026, Nils Ost <home@nijos.de>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
from __future__ import absolute_import, division, print_function


__metaclass__ = type
import requests

from ansible.module_utils.basic import AnsibleModule


DOCUMENTATION = r"""
---
module: inform_host

author: Nils Ost (@nils-ost)

version_added: "1.0.0"

short_description: override inform_host for device adoption

description:
    - if the unificontroller is running inside a docker-container,
    - it is required to override inform_host for new devices being able to reach controller during adoption
    - this module is able to override inform_host or reset it to it's default

options:
    url:
        description:
            - the full URL of API-Endpoint
        required: true
        type: str
    session:
        description:
            - the session used for authentication on API-Endpoint
            - needs to be non strict (which is done by module login)
        required: true
        type: str
    override:
        description:
            - wether inform_host should be overriden, or the system-default be used
        required: false
        type: bool
        default: True
    location:
        description:
            - if overriding inform_host, this is the value to use
        required: false
        type: str
        default: None
"""

override = (dict(type="bool", required=False, default=True),)
location = (dict(type="str", required=False, default=None),)

EXAMPLES = r"""
# override inform_host
- name: set inform host location
  nils_ost.unifinetworkapplication.inform_host:
    url: "{{ una.url }}"
    session: "{{ una.session }}"
    location: "{{ ansible_host }}"
  delegate_to: localhost
"""

RETURN = r"""
"""


def run_module():
    # define available arguments/parameters a user can pass to the module
    module_args = dict(
        url=dict(type="str", required=True),
        session=dict(type="str", required=True, no_log=True),
        override=dict(type="bool", required=False, default=True),
        location=dict(type="str", required=False, default=None),
    )

    # seed the result dict in the object
    # we primarily care about changed and state
    # changed is if this module effectively modified the target
    # state will include any data that you want your module to pass back
    # for consumption, for example, in a subsequent task
    result = dict(
        changed=False,
    )

    # the AnsibleModule object will be our abstraction working with Ansible
    # this includes instantiation, a couple of common attr would be the
    # args/params passed to the execution, as well as if the module
    # supports check mode
    module = AnsibleModule(
        argument_spec=module_args,
        supports_check_mode=True,
    )

    try:
        if module.params["override"] and module.params.get("location") is None:
            module.fail_json(
                msg='"location" is required if "override" is "True"',
                **result,
            )

        s = requests.Session()
        s.headers["Content-Type"] = "application/json"
        s.verify = False
        s.cookies["unifises"] = module.params["session"]

        # query existing data
        response = s.get(module.params["url"] + "/api/s/default/get/setting")
        if not response.status_code == 200:
            module.fail_json(msg=f"API query did not work: {response.text}", **result)

        # parsing existing data
        identity, mgmt = (None, None)
        for element in response.json().get("data", list()):
            if element.get("key") == "super_identity":
                identity = element
            if element.get("key") == "super_mgmt":
                mgmt = element
        if identity is None or mgmt is None:
            module.fail_json(
                msg=f"missing data in API query: {response.text}",
                **result,
            )

        # check if change is needed
        if mgmt.get("override_inform_host") == module.params["override"] and (
            mgmt.get("override_inform_host_location") == module.params["location"]
            or not module.params["override"]
        ):
            module.exit_json(msg="setting already as expected", **result)

        # early exit for check_mode
        result["changed"] = True
        if module.check_mode:
            if module.params["location"]:
                module.exit_json(msg="would have set Override: False", **result)
            else:
                module.exit_json(
                    msg=f"would have set Override: True to Location: {module.params['location']}",
                    **result,
                )

        # if override enabled set hostname in super_identity
        if module.params["override"]:
            identity["hostname"] = module.params["location"]
            response = s.post(
                module.params["url"] + "/api/s/default/set/setting/super_identity",
                json=identity,
            )
            if not response.status_code == 200:
                module.fail_json(
                    msg=f"something did not work setting super_identity: {response.text}",
                    **result,
                )

        # set Override_inform_host* in super_mgmt
        mgmt["override_inform_host"] = module.params["override"]
        if module.params["override"]:
            mgmt["override_inform_host_location"] = module.params["location"]
        response = s.post(
            module.params["url"] + "/api/s/default/set/setting/super_mgmt",
            json=mgmt,
        )
        if not response.status_code == 200:
            module.fail_json(
                msg=f"something did not work setting super_mgmt: {response.text}",
                **result,
            )

        module.exit_json(**result)

    except Exception as e:
        module.fail_json(msg=f"Error: {e}", **result)


def main():
    run_module()


if __name__ == "__main__":
    main()
