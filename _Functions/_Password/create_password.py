from _Functions._Resources import grab_resource_data
import leoauth, ast

def create_password_func (resource_name: str) -> (dict):
    """
    This function is meant to generate the password.

    :param resource_name: The current resource name that will be used to get the otp from.
    :type resource_name: str

    :return: If the password has been created, the Password and Expiry countdown are returned with a Success Status. If something happens, an Error Status is returned with an Error Message.
    :rtype: dict
    """

    # Grab the resource data.
    grab_resource_data_response = grab_resource_data.grab_resource_secret_func(resource_name=resource_name)

    # Check if an error occurred.
    if (grab_resource_data_response["Status"] == 'Error'):

        # Return the error.
        return grab_resource_data_response

    # Set the found resource data.
    found_raw_data = grab_resource_data_response["Data"]

    # Convert the found data into a dictionary.
    found_data = ast.literal_eval(found_raw_data)

    # Extract the secret type and secret.
    secret_type = found_data["Type"]
    secret = found_data["Secret"]

    # Check if the password type is LeoAuth.
    if (secret_type == 'leoauth'):

        # Generate the password.
        generated_password = leoauth.leoauth.generate_leoauth_password(secret=secret)

        # Check the expiry time.
        expiry_in_seconds = leoauth.time_remaining(type='leoauth', secret=secret)
        
    # Else, its regular totp.
    else:

        # Set the totp parameters.
        algorithm = found_data["Algorithm"]
        digits = found_data["Digits"]
        period = found_data["Period"]

        # Generate the password.
        generated_password = leoauth.totp.generate_totp_password(secret=secret, algorithm=algorithm, digits=digits, period=period)

        # Check the expiry time.
        expiry_in_seconds = leoauth.time_remaining(type='totp', totp_period=period)

    # Return a success message.
    return {
        'Status': 'Success',
        'Password': generated_password,
        'Expiry': expiry_in_seconds
    }