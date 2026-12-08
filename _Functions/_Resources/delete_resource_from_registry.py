import winreg, re

def delete_resource_from_registry_func (title: str) -> (dict):
    """
    This function is meant to delete a resource from the registry.

    :param title: The resource title.
    :type title: str

    :returns: If the resource was deleted, a Success Status is returned. If something happens, an Error Status with a Message are returned.
    :rtype: dict
    """

    # Check if the title is not provided.
    if (not title):

        # Return an error.
        return {'Status': 'Error', 'Message': 'Title was not provided.'}

    # Check if the title is not in a legal format.
    if (not re.fullmatch(r'[A-Za-z0-9 ]{1,50}', title)):

        # Return an error.
        return {'Status': 'Error', 'Message': 'Title is not in a legal format.'}

    try:

        # Open the registry with the write path to set for write.
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\LeoManage\LeoAuth\Resources") as key:

            # Delete the password check.
            winreg.DeleteValue(key, title.strip())

        # Return success.
        return {'Status': 'Success'}

    # Check if an exception occurred.
    except Exception:

        # Return an error.
        return {'Status': 'Error', 'Message': 'Sorry, something went wrong. Error code: 123456'}