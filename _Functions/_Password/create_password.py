from _Functions._Resources import grab_resource_secret
import leoauth

def create_password_func (resource_name: str) -> (dict):
    """
    This function is meant to generate the password.

    :param resource_name: The current resource name that will be used to get the otp from.
    :type resource_name: str

    :return: If the password has been created, the Password and Expiry countdown are returned with a Success Status. If something happens, an Error Status is returned with an Error Message.
    :rtype: dict
    """

    # Grab the resource secret.
    grab_resource_secret_response = grab_resource_secret.grab_resource_secret_func(resource_name=resource_name)

    # Check if an error occurred.
    if (grab_resource_secret_response["Status"] == 'Error'):

        # Return the error.
        return grab_resource_secret_response

    # Set the found secret.
    found_secret = grab_resource_secret_response["Secret"]

    # Check the secret type.
    secret_type = leoauth.check_secret_type(secret=found_secret)

    # Check if the password type is LeoAuth.
    if (secret_type == 'leoauth'):

        # Generate the password.
        generated_password = leoauth.leo.now(secret=found_secret)

        # Check the expiry time.
        expiry_in_seconds = leoauth.time_remaining(type='leoauth', secret=found_secret)
        
    # Else, its regular totp.
    else:

        # Generate the password.
        generated_password = leoauth.otp.now(secret=found_secret)

        # Check the expiry time.
        expiry_in_seconds = leoauth.time_remaining(type='totp')

    # Return a success message.
    return {
        'Status': 'Success',
        'Password': generated_password,
        'Expiry': expiry_in_seconds
    }