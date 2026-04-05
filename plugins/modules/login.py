#!/usr/bin/python

# Copyright: (c) 2026, Nils Ost <home@nijos.de>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
from __future__ import absolute_import, division, print_function


__metaclass__ = type
import requests

from ansible.module_utils.basic import AnsibleModule


DOCUMENTATION = r"""
---
module: login

author: Nils Ost (@nils-ost)

version_added: "1.0.0"

short_description: create una API session (login)

description:
    - For other Unify Network Application endpoints a valid session is required,
    - this modules executes a login on an una instance and returns the corresponding session
    - the session created by this module is explicitly not created as strict, which omits the csfr_token

options:
    protocol:
        description:
            - wether http or https is used on unificontroller
        required: false
        type: str
        default: 'https'
        choices: ['http', 'https']
    host:
        description:
            - host (-address) of unificontroller API endpoint
        required: true
        type: str
    port:
        description:
            - host-port of unificontroller API endpoint
        required: false
        type: int
        default: 8443
    user:
        description:
            - user (email) to authenticate on unificontroller instance
        required: true
        type: str
    password:
        description:
            - password to authenticate on unificontroller instance
        required: true
        type: str
"""

EXAMPLES = r"""
# fetch a token
- name: login to unificontroller api
  nils_ost.unifinetworkapplication.login:
    host: "{{ ansible_host }}"
    port: 8443
    user: "{{ root_email }}"
    password: "{{ root_password }}"
  delegate_to: localhost
  register: una
"""

RETURN = r"""
url:
    description:
        - the URL build from protocol, host and port, to be used on other modules
    type: str
    returned: always
    sample: 'https://192.168.56.201:8443'
session:
    description:
        - newly created API session for given user
    type: str
    returned: always
"""


def run_module():
    # define available arguments/parameters a user can pass to the module
    module_args = dict(
        protocol=dict(type="str", default="https", choices=["http", "https"]),
        host=dict(type="str", required=True),
        port=dict(type="int", required=False, default=8443),
        user=dict(type="str", required=True),
        password=dict(type="str", required=True, no_log=True),
    )

    # seed the result dict in the object
    # we primarily care about changed and state
    # changed is if this module effectively modified the target
    # state will include any data that you want your module to pass back
    # for consumption, for example, in a subsequent task
    result = dict(
        changed=False,
        url=None,
        session=None,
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
        s = requests.Session()
        s.headers["Content-Type"] = "application/json"
        s.verify = False

        data = dict(
            username=module.params["user"],
            password=module.params["password"],
            remember=False,
            strict=False,
        )

        result[
            "url"
        ] = f"{module.params['protocol']}://{module.params['host']}:{module.params['port']}"
        response = s.post(
            result["url"] + "/api/login",
            json=data,
        )

        if not response.status_code == 200:
            module.fail_json(
                msg=f"error logging in: {response.text}",
                **result,
            )

        if "unifises" not in s.cookies:
            module.fail_json(msg="API response not containing a session", **result)

        result["session"] = s.cookies["unifises"]
        module.exit_json(**result)

    except Exception as e:
        module.fail_json(msg=f"Error: {e}", **result)


def main():
    run_module()


if __name__ == "__main__":
    main()
