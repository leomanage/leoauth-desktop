from _Functions._Resources import list_resources
import winreg, keyring, re, leoauth
from _Functions import initialise
from win32 import win32crypt

def add_resource_to_registry_func (title: str, secret: str) -> (dict):
    """
    This function saves the resource name and its secret key in the registry in encrypted format.

    :param title: The resource title.
    :type title: str
    
    :param resource: The provided resource secret.
    :type resource: str

    :returns: If the resource was added, a Success Status is returned. If something happens, an Error Status with a Message are returned.
    :rtype: dict
    """
    
    try:

        # Check if the title is not provided.
        if (not title):

            # Return an error.
            return {'Status': 'Error', 'Message': 'Title was not provided.'}

        # Check if the secret is not provided.
        if (not secret):

            # Return an error.
            return {'Status': 'Error', 'Message': 'Secret was not provided.'}

        # Check if the title is not in a legal format.
        if (not re.fullmatch(r'[A-Za-z0-9 ]{1,50}', title)):

            # Return an error.
            return {'Status': 'Error', 'Message': 'Title is not in a legal format.'}

        # Check if the resource exists.
        resource_list = list_resources.list_resources_func()
        if(resource_list):
            if (title.strip() in resource_list):
                return {'Status': 'Error', 'Message': 'Resource already exists.'}

        try:

            # Check if the secret was legal.
            leoauth.check_secret_type(secret=secret)

        # Check if there was an exception.
        except Exception:

            # Return an error.
            return {'Status': 'Error', 'Message': 'Secret is not in a legal format.'}

        # Grab the resource key or create one.
        found_resource_key = keyring.get_password("LeoAuth-R", "LeoAuth")
        if (not found_resource_key):
            if (not initialise.create_resource_key_func()):
                return {'Status': 'Error', 'Message': 'Sorry, an error occurred. Error Code: 123456'}
            found_resource_key = keyring.get_password("LeoAuth-R", "LeoAuth")
            if (not found_resource_key):
                return {'Status': 'Error', 'Message': 'Sorry, an error occurred. Error Code: 123456'}
            
        # Encode the resource secret.
        encodedResourceSecret = secret.encode()

        # Protect the resource secret with DPAPI using DUID as optional entropy.
        protectedResourceSecret = win32crypt.CryptProtectData(encodedResourceSecret, None, found_resource_key.encode(), None, None, 0)

        # Open the registry with the write path to set for write.
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\LeoManage\LeoAuth\Resources") as key:

            # Write the encrypted resource secret into the registry.
            winreg.SetValueEx(key, title.strip(), 0, winreg.REG_BINARY, protectedResourceSecret)

            # Return a success message.
            return {'Status': 'Success'}

    # Check if an exception occurs.
    except Exception:

        # Return an error.
        return {'Status': 'Error', 'Message': 'Sorry, an error occurred. Error Code: 123456'}
