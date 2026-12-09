"""
This file includes all functions responsible for initialising and managing the application.
"""

from _Functions._Resources import delete_resource_from_registry
from _Functions._Resources import list_resources
import winreg, secrets, string, keyring
from win32 import win32cred

def check_app_initialisation_func () -> (bool):
    """
    This function is meant to check if the app was initialised.

    :return: If the app initialisation check passed, true is returned. If not, False is returned.
    :rtype: bool
    """

    try:

        # Open the registry to read from.
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"Software\LeoManage\LeoAuth") as key:

            # Grab the data value.
            initialised_status, _ = winreg.QueryValueEx(key, "initialised")

            # Return the result.
            if (initialised_status):
                return 1
            return 0
        
    # Check if key or value was not found.
    except FileNotFoundError:

        # Return the status.
        return 0

def grab_app_information_func () -> (dict):
    """
    This function is meant to grab the application iformation to be displayed.

    :return: If found a Success Status is returned with all the application information. If something happens, an Error Status is returned with a Message.
    :rtype: dict
    """

    # Define the expected registry values.
    registry_values = {
        "initialised": None,
        "time_out": None,
        "hello_there": None,
        "version": None,
        "setup_time_stamp": None
    }

    try:

        # Open the registry to read from.
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r"Software\LeoManage\LeoAuth",0,winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as key:

            # Iterate through the expected values.
            for value_name in registry_values:

                try:

                    # Grab the data value.
                    registry_values[value_name], _ = winreg.QueryValueEx(key, value_name)

                except FileNotFoundError:
                    pass
    except FileNotFoundError:
        return {"Status": "Error", "Message": "LeoAuth registry key not found."}
    except OSError:
        return {"Status": "Error", "Message": "Unable to read application information."}
    return {"Status": "Success", **registry_values}

def create_resource_key_func () -> (bool):
    """
    This function is meant to create an encryption key for the resources.

    :return: If the key was created and saved then True is returned. If not, False is returned.
    :rtype: bool
    """

    try:

        # Create the letters and number set.
        alphabet = string.ascii_letters + string.digits

        # Return the joined string.
        createdKey = ''.join(secrets.choice(alphabet) for _ in range(43))

        # Check if the resource key credential exists.
        if (keyring.get_password("LeoAuth-R", "LeoAuth") is not None):

            # Delete the resource key credential manager.
            win32cred.CredDelete("LeoAuth-R", win32cred.CRED_TYPE_GENERIC, 0)

        # Write the resource key to the credential manager.
        keyring.set_password("LeoAuth-R", "LeoAuth", createdKey)

        # Return True.
        return True

    # Check if an exception occured.
    except Exception:

        # Return False.
        return False

def check_timeout_func () -> (int | None):
    """
    This function is meant to check if timeout is set and return the value.

    :return: If the timeout is set, the value is returned. The value is in minutes from 0-60.
    :rtype: int
    """

    try:

        # Open the registry to read from.
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"Software\LeoManage\LeoAuth") as key:

            # Grab the data value.
            time_out, _ = winreg.QueryValueEx(key, "time_out")

            # Check if the value is correct.
            if (isinstance(time_out, int) and time_out in range(0, 61)):

                # Return the value.
                return time_out

            # Return None.
            return None

    # Check if key or value was not found.
    except FileNotFoundError:

        # Return None.
        return None

def check_hello_there_func () -> (int | None):
    """
    This function is meant to check if hello there is set and return the value.

    :return: If the hello there is set, the value is returned.
    :rtype: int
    """

    try:

        # Open the registry to read from.
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"Software\LeoManage\LeoAuth") as key:

            # Grab the data value.
            hello_there_status, _ = winreg.QueryValueEx(key, "hello_there")
            
            # Check if the value is correct.
            if (isinstance(hello_there_status, int) and hello_there_status == 1 or hello_there_status == 0):

                # Return the value.
                return hello_there_status

            # Return None.
            return None

    # Check if key or value was not found.
    except FileNotFoundError:

        # Return None.
        return None

def set_timeout_func (time_out: int) -> (dict):
    """
    This function is meant to write a new timeout value.

    :return: A Success Status if the timeout is set, otherwise an Error Status with a Message.
    :rtype: dict
    """

    try:

        # Check if the value is not correct.
        if (type(time_out) is not int or time_out not in range(0, 61)):
            return {"Status": "Error", "Message": "Timeout has to be between 0-60."}

        # Open the registry to write to.
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"Software\LeoManage\LeoAuth", 0, winreg.KEY_SET_VALUE | winreg.KEY_WOW64_64KEY) as key:

            # Set the timeout value.
            winreg.SetValueEx(key, "time_out", 0, winreg.REG_DWORD, time_out)

            # Return a success message.
            return {"Status": "Success"}

    # Return any errors.
    except PermissionError:
        return {"Status": "Error", "Message": "Administrator privileges are required."}
    except FileNotFoundError:
        return {"Status": "Error", "Message": "Key not found. Please re-install LeoAuth."}
    except OSError:
        return {"Status": "Error", "Message": "Unable to set the timeout value."}

def set_hello_there_func (status: str) -> (dict):
    """
    This function is meant to toggle hello there status.

    :return: A Success Status if the status is set, otherwise an Error Status with a Message.
    :rtype: dict
    """

    try:

        # Check if the status is not correct.
        if (type(status) is not str or status not in ("on", "off")):
            return {"Status": "Error", "Message": "Hello there status has to be either on or off."}

        # Check if timeout is not correctly set.
        if (check_timeout_func() == None or check_timeout_func() not in range(1, 61)):
            return {"Status": "Error", "Message": "Timeout needs to be configured first and not be set to 0 (disabled)."}

        # Convert the status.
        if (status == 'on'):
            hello_status = 1
        else:
            hello_status = 0

        # Open the registry to write to.
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"Software\LeoManage\LeoAuth", 0, winreg.KEY_SET_VALUE | winreg.KEY_WOW64_64KEY) as key:

            # Set the timeout value.
            winreg.SetValueEx(key, "hello_there", 0, winreg.REG_DWORD, hello_status)

            # Return a success message.
            return {"Status": "Success"}

    # Return any errors.
    except PermissionError:
        return {"Status": "Error", "Message": "Administrator privileges are required."}
    except FileNotFoundError:
        return {"Status": "Error", "Message": "Key not found. Please re-install LeoAuth."}
    except OSError:
        return {"Status": "Error", "Message": "Unable to set the hello there status."}











def delete_all_resources_from_registry_func () -> (bool):
    """
    This function is meant to delete all resources.

    :return: If all the resources are deleted, True is returned. If something happens, False is returned.
    :rtype: bool
    """

    # List all the resources.
    resources_titles = list_resources.list_resources_func()

    # Create a for loop.
    for single_resource in resources_titles:

        # Delete the resource.
        delete_resource_from_registry_response = delete_resource_from_registry.delete_resource_from_registry_func(title=single_resource)

        # Check if an error occurred.
        if (delete_resource_from_registry_response["Status"] == 'Error'):

            # Return False.
            return False

    # Return True.
    return True

def delete_resource_key_func () -> (bool):
    """
    This function is meant to delete the resource key.

    :return: If the key is deleted, True is returned. If something happens, False is returned.
    :rtype: bool
    """

    try:

        # Delete the resource key credential manager.
        win32cred.CredDelete("LeoAuth-R", win32cred.CRED_TYPE_GENERIC, 0)

    # Check if an exception occured.
    except Exception:

        # Return False.
        return False