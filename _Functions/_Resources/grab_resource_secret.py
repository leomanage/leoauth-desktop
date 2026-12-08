from win32 import win32crypt
import keyring, winreg

def grab_resource_secret_func (resource_name: str) -> (dict):
    """
    This function is meant to grab the resource secret in its raw form.

    :param resource_name: The name of the resource that the secret will be returned for.
    :type resource_name: str

    :return: If the resource has been found, the Secret is returned with a Success Status. If something happens, an Error Status is returned with an Error Message.
    :rtype: dict
    """

    try:

        # Grab the resource key from the credential manager.
        found_raw_resource_key = keyring.get_password("LeoAuth-R", "LeoAuth")

        # Check if the resource key was not found.
        if (not found_raw_resource_key):

            # Return an error.
            return {'Status': 'Error', 'Message': 'Sorry, an error occurred. Error Code: 123456'}

        # Open the registry to read from.
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\LeoManage\LeoAuth\Resources") as key:

            # Grab the data value.
            raw_resource_secret, _ = winreg.QueryValueEx(key, resource_name)

        # Unprotect the resource secret with DPAPI as entropy.
        unprotected_resource_secret = win32crypt.CryptUnprotectData(raw_resource_secret, found_raw_resource_key.encode('utf-8'), None, None, 0)[1]

        # Return a success message.
        return {'Status': 'Success', 'Secret': unprotected_resource_secret.decode()}

    # Check if an exception occurred.
    except Exception:

        # Return an error.
        return {'Status': 'Error', 'Message': 'Sorry, an error occurred. Error Code: 1234565'}