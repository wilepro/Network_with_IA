from fastmcp import FastMCP
from netmiko import ConnectHandler
import requests
from requests.auth import HTTPBasicAuth
import urllib3

urllib3.disable_warnings()

DEVICES = {
    "R1": {
        "device_type": "cisco_ios",
        "host": "192.168.1.211",
        "username": "john",
        "password": "cisco"
    },
    "R2": {
        "device_type": "cisco_ios",
        "host": "192.168.1.212",
        "username": "john",
        "password": "cisco"
    },
    "R3": {
        "device_type": "cisco_ios",
        "host": "192.168.1.213",
        "username": "john",
        "password": "cisco"
    },
    "R4": {
        "device_type": "cisco_ios",
        "host": "192.168.1.214",
        "username": "john",
        "password": "cisco"
    },
    "R5": {
        "device_type": "cisco_iosxe",
        "host": "192.168.1.215",
        "username": "john",
        "password": "cisco"
    },
}


mcp = FastMCP("eve-network")

def connect(device):
    """
    Open a connection to my device with Netmiko
    """
    if device not in DEVICES:
        raise ValueError("Unknown Device")
    return ConnectHandler(**DEVICES[device])

@mcp.tool()
def list_devices():
    """
    List all the devices in the network topology
    """
    devices = []
    for device_name, device_info in DEVICES.items():
        device_dict = {
            "name": device_name,
            "host": device_info["host"],
            "type": device_info["device_type"]
        }
        devices.append(device_dict)
    return devices

@mcp.tool()
def run_show_command(device, command):
    """
    Run a show command against a device in the topology using Netmiko
    """
    conn = connect(device)
    result = conn.send_command(command)
    conn.disconnect()
    return result


@mcp.tool()
def make_configuration_changes(device, config):
    """
    Send configuration changes to the device using Netmiko
    """
    conn = connect(device)
    commands = []
    lines = config.splitlines()
    for line in lines:
        if line != "":
            commands.append(line)
    result = conn.send_config_set(commands)
    conn.save_config()
    conn.disconnect()
    return result

@mcp.tool()
def restconf_get(device, resource):
    """
    Send a RESTCONF GET request to IOSXE device
    Resource has to start with a "/" 
    """
    device = DEVICES[device]
    url = f"https://{device["host"]}{resource}"
    response = requests.get(
        url=url,
        headers={"Accept": "application/yang-data+json"},
        auth=HTTPBasicAuth(device["username"], device["password"]),
        verify=False,
    )
    return response.json()


if __name__ == "__main__":
    mcp.run()
