import winreg

def list_resources_func () -> (list | None):
    """
    This function is used to list all the resource names that are saved in the registry.
    
    :return: A list of the resources are returned. If none is found, None is returned.
    :rtype: list, None
    """

    try:

        # Open the registry key for read.
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\LeoManage\LeoAuth\Resources", 0, winreg.KEY_READ) as key:

            # Query number of values and enumerate them.
            _, values, _ = winreg.QueryInfoKey(key)
            
            # Initialize the resources list.
            resources = []

            # Create a for loop.
            for i in range(values):

                # Grab the names of the entries.
                name, _, _ = winreg.EnumValue(key, i)

                # Append the found name.
                resources.append(name)

            # If a list is present, return it. If not, return None.
            return resources if resources else None

    # Check if an exception occured.
    except Exception:

        # Return None.
        return None