"""
This file includes all functions responsible for initialising and managing the application.
"""

from _Functions._Resources import delete_resource_from_registry
from _Functions._Resources import list_resources
import winreg, secrets, string, keyring
from datetime import datetime
from win32 import win32cred

def initialise_app_func (app_version: str) -> (bool):
    """
    This function is meant to initialize the app for first start.

    :param providedAppVersion: The application version.
    :type providedAppVersion: str

    :return: If the writing proccess was successful, a true is returned. If not, False is returned.
    :rtype: bool
    """

    try:

        try:

            # Open the registry to read from.
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\LeoManage\LeoAuth") as key:

                # Grab the data value.
                initialised_status, _ = winreg.QueryValueEx(key, "initialised")

        # Check if key or value was not found.
        except FileNotFoundError:

            # Set the status.
            initialised_status = 0

        # Check if the status was not initialised.
        if (not initialised_status):
            
            # Check if the resource key creation failed.
            if (not create_resource_key_func()):

                # Return false.
                return False

            # Grab the current date and time.
            currentDateTime = datetime.now()

            # Write information to the registry.
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\LeoManage\LeoAuth") as key:

                # Version.
                winreg.SetValueEx(key, "version", 0, winreg.REG_SZ, app_version)

                # Timestamp.
                winreg.SetValueEx(key, "setup_time_stamp", 0, winreg.REG_SZ, currentDateTime.isoformat())

                # Timeout.
                winreg.SetValueEx(key, "time_out", 0, winreg.REG_DWORD, 15)

                # Initialised status.
                winreg.SetValueEx(key, "initialised", 0, winreg.REG_DWORD, 1)

            # Return True.
            return True
        
    # Check if an exception occured.
    except Exception:

        # Return False.
        return False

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

def set_timeout_func (time_out: int) -> (bool):
    """
    This function is meant to set the timeout value in minutes.

    :param time_out: The timeout value from 0-60.
    :type time_out: int

    :return: Whether the timeout was successfully set.
    :rtype: bool
    """

    # Check if the value is correct.
    if (type(time_out) is not int or time_out not in range(0, 61)):

        # Return False.
        return False

    try:

        # Open or create the registry key.
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, r"Software\LeoManage\LeoAuth", 0, winreg.KEY_SET_VALUE) as key:

            # Set the timeout value.
            winreg.SetValueEx(key, "time_out", 0, winreg.REG_DWORD, time_out)

            # Return True.
            return True

    # Check if an error occurred.
    except OSError:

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
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\LeoManage\LeoAuth") as key:

            # Grab the data value.
            time_out, _ = winreg.QueryValueEx(key, "time_out")

            # Check if the value is correct.
            if (isinstance(time_out, int) and time_out in range(0, 60)):

                # Return the value.
                return time_out

            # Return None.
            return None

    # Check if key or value was not found.
    except FileNotFoundError:

        # Return None.
        return None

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