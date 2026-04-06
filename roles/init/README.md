# nils_ost.unifinetworkapplication.init

**initial configuration of Unifi Network Application**

Version added: 1.0.0

- [Synopsis](#synopsis)
- [Role Variables](#role-variables)
  - [Choosing una\_country](#choosing-una_country)
    - [Example](#example)


## Synopsis

just executes initial configuration of Unifi Network Application to bring system in a working state for manual configuration. requires already running Unifi Network Application (e.g. through role ``install_with_docker``)


## Role Variables

| Variable          | Type | Default            | Comment                                                                                                 |
| ----------------- | ---- | ------------------ | ------------------------------------------------------------------------------------------------------- |
| una_user_name     | str  | admin              | login name of admin user to be created                                                                  |
| una_user_email    | str  | admin@some.domain  | admin user needs an email address, here it is defined                                                   |
| una_user_password | str  | yourSecre1Pas!word | password of admin user to be created                                                                    |
| una_port          | int  | 8443               | port to be used for web and API communication                                                           |
| una_network_name  | str  | default            | name of your UNA network instance                                                                       |
| una_country       | int  | 276                | UNA requires your country to be configured during setup (more information about countrycode, see below) |
| una_timezone      | str  | Europe/Berlin      | timezone to be set for UNA                                                                              |


### Choosing una_country

During the initial setup wizard UNA requires the Country to be choosen. In the background this is transmitted as an integer, that comes from a select-box. The content of this selectboy is stored in the variable `una_countrys`. Therefore you just have to reverence this dictionary, by looking up the name of your country and it gives back the corresponding code.

> [!NOTE]
> The default code `276` is the one for Germany

#### Example

Assuming you are in France

```yaml
una_country: "{{ una_countrys['France'] }}
```
