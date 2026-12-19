from _Functions._Resources import list_resources
import winreg, keyring, re, leoauth, json
from _Functions import initialise
from win32 import win32crypt

def add_resource_to_registry_func (issuer: str, name: str, secret: str, totp_algorithm: str, totp_digits: int, totp_period: int) -> (dict):
    """
    This function saves the resource name and its secret key in the registry in encrypted format.

    :param issuer: The issuer of the resource. Optional.
    :type issuer: str

    :param secret: The provided resource secret.
    :type secret: str

    :param name: The name of the resource.
    :type name: str

    :param totp_algorithm: The algorithm of the resource. Relavant for TOTP resources.
    :type totp_algorithm: str

    :param totp_digits: The amount of digits of the final password. Relavant for TOTP resources.
    :type totp_digits: str

    :param totp_period: The interval period of the resource. Relavant for TOTP resources.
    :type totp_period: str
    
    :returns: If the resource was added, a Success Status is returned. If something happens, an Error Status with a Message are returned.
    :rtype: dict
    """
    
    try:

        # Check if the name was not provided.
        if (not name):

            # Return an error.
            return {'Status': 'Error', 'Message': 'Name was not provided.'}

        # Check if the secret is not provided.
        if (not secret):

            # Return an error.
            return {'Status': 'Error', 'Message': 'Secret was not provided.'}

        # Check if the name is not in a legal format.
        if (not 1 <= len(name) <= 256 or ":" in name):

            # Return an error.
            return {'Status': 'Error', 'Message': 'Name is not in a legal format.'}

        # Set the title.
        title = name.strip()
        
        # Check if the issuer was provided.
        if (issuer):

            # Check if the issuer is not in a legal format.
            if (not 1 <= len(issuer) <= 256 or ":" in issuer):

                # Return an error.
                return {'Status': 'Error', 'Message': 'Issuer is not in a legal format.'}

            # Set the title.
            title = f'{issuer.strip()}:{name.strip()}'

        # Check if the resource exists.
        resource_list = list_resources.list_resources_func()
        if(resource_list):
            if (title.strip() in resource_list):
                return {'Status': 'Error', 'Message': 'Resource already exists.'}

        try:

            # Check the secret type.
            secret_type = leoauth.check_secret_type(secret=secret)

        # Check if there was an exception.
        except Exception:

            # Return an error.
            return {'Status': 'Error', 'Message': 'Secret is not supported or is invalid.'}

        # Create the resource to save.
        resource_to_save = {
            'Type': secret_type,
            'Secret': secret
        }

        # Check if secret type is Totp.
        if (secret_type == 'totp'):

            # Default parameters if none is provided.
            if (totp_algorithm is None):
                totp_algorithm = 'SHA1'
            if (totp_digits is None):
                totp_digits = 6
            if (totp_period is None):
                totp_period = 30

            # Check if the algorithms is not supported.
            supported_algorithms = ['SHA1','SHA256','SHA512']
            if ((not isinstance(totp_algorithm, str) or totp_algorithm not in supported_algorithms)):

                # Return an error.
                return {'Status': 'Error', 'Message': 'Unsupported algorithm. SHA1, SHA256, and SHA512 are supported.'}

            # Check if the digit length is not supported.
            if ((not isinstance(totp_digits, int) or totp_digits not in (6, 8))):

                # Return an error.
                return {'Status': 'Error', 'Message': 'Unsupported password length. 6 and 8 are supported.'}

            # Check if the period is not supported.
            if ((not isinstance(totp_period, int) or totp_period not in (15, 30, 60))):

                # Return an error.
                return {'Status': 'Error', 'Message': 'Unsupported period. 15, 30, and 60 seconds are supported.'}

            # Add the totp parameters.
            resource_to_save['Algorithm'] = totp_algorithm
            resource_to_save['Digits'] = totp_digits
            resource_to_save['Period'] = totp_period

        # Grab the resource key or create one.
        found_resource_key = keyring.get_password("LeoAuth-R", "LeoAuth")
        if (not found_resource_key):
            if (not initialise.create_resource_key_func()):
                return {'Status': 'Error', 'Message': 'Sorry, an error occurred. Error Code: 123456'}
            found_resource_key = keyring.get_password("LeoAuth-R", "LeoAuth")
            if (not found_resource_key):
                return {'Status': 'Error', 'Message': 'Sorry, an error occurred. Error Code: 123456'}
        
        # Encode the resource information.
        encoded_resource_info = json.dumps(resource_to_save).encode()

        # Protect the resource information with DPAPI.
        protected_resource_info = win32crypt.CryptProtectData(encoded_resource_info, None, found_resource_key.encode(), None, None, 0)

        # Open the registry with the write path to set for write.
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\LeoManage\LeoAuth\Resources") as key:

            # Write the encrypted resource secret into the registry.
            winreg.SetValueEx(key, title.strip(), 0, winreg.REG_BINARY, protected_resource_info)

            # Return a success message.
            return {'Status': 'Success'}

    # Check if an exception occurs.
    except Exception:

        # Return an error.
        return {'Status': 'Error', 'Message': 'Sorry, an error occurred. Error Code: 123456'}
