from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QPushButton, QWidget, QLineEdit, QDialog, QLabel, QMessageBox, QComboBox, QProgressBar, QToolButton, QHBoxLayout
from _Functions._Resources import add_resource_to_registry, list_resources, delete_resource_from_registry
from _Functions._Password import create_password
from PySide6.QtGui import QAction, QIcon
import sys, webbrowser, os, time, ctypes
from PySide6.QtCore import Qt, QTimer
from _Functions import initialise
from ctypes import wintypes

class MainWindow(QMainWindow):

    def __init__ (self):
        super().__init__()

        # Set static information.
        self.APP_VERSION = '2.0.0'

        # Create the main window.
        self.create_main_window()

    def create_main_window (self):
        """
        This is the main file meant to construct the entire application window, buttons, and inputs.
        """

        # Create the main window.
        self.setWindowTitle("LeoAuth")
        self.setWindowIcon(QIcon(self.resource_path_func('_Assets/Icon.png')))
        self.setWindowFlags(Qt.Window | Qt.MSWindowsFixedSizeDialogHint)
        self.setMinimumWidth(300)
        layout = QVBoxLayout()
        self.app_timeout_time = 0
        self.app_first_launch_status = True
        self.hello_there_status = False

        # Menu bar.
        menu_bar = self.menuBar()
        options_menu = menu_bar.addMenu('&Options')

        # Add resource button.
        add_resource_button = QAction('&Add', self)
        add_resource_button.triggered.connect(self.add_resource_func)
        options_menu.addAction(add_resource_button)

        # Delete resource button.
        delete_resource_button = QAction('&Delete', self)
        delete_resource_button.triggered.connect(self.delete_resource_func)
        options_menu.addAction(delete_resource_button)

        # Security button.
        self.securityButton = QAction('&Security')

        # About menu.
        about_menu = menu_bar.addMenu('&About')
        about_leoauth_client = QAction('A&bout LeoAuth', self)
        about_leoauth_client.setToolTip('Show information about LeoAuth.')
        about_leoauth_client.triggered.connect(self.about_leoauth_dialog)
        about_menu.addAction(about_leoauth_client)

        # Resource list.
        self.main_resource_selector = QComboBox()
        self.main_resource_selector.addItem('Select a Resource')
        self.main_resource_selector.setCurrentIndex(0)
        self.main_resource_selector.currentTextChanged.connect(self.generate_password_func)
        self.resource_timeout_timer = QTimer(self)
        self.resource_timeout_timer.setSingleShot(True)
        self.resource_timeout_timer.timeout.connect(self.reset_after_timeout_func)
        self.main_resource_selector.setToolTip('Select a resource.')
        layout.addWidget(self.main_resource_selector)

        # Generated password input.
        self.main_password_input = QLineEdit()
        self.main_password_input.setPlaceholderText('Select a resource...')
        self.main_password_input.setReadOnly(True)
        self.main_password_input.setToolTip('Your generated password will appear here.')
        self.main_password_input.setAlignment(Qt.AlignCenter)
        self.main_password_input.mousePressEvent = self.copy_password_func
        layout.addWidget(self.main_password_input)

        # Password countdown bar.
        self.password_countdown = QProgressBar()
        self.password_countdown.setRange(0, 30)
        self.password_countdown.setValue(0)
        self.password_countdown.setFormat('%v seconds remaining')
        self.password_countdown.setAlignment(Qt.AlignCenter)
        self.password_timer = QTimer(self)
        self.password_timer.timeout.connect(self.update_countdown_func)
        layout.addWidget(self.password_countdown)

        # Set the window widget.
        central_widget = QWidget()
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)

        # Refresh the resources.
        self.refresh_resource_list_func()

        # Initialise the application.
        app_initialisation_status = initialise.check_app_initialisation_func()
        if (not app_initialisation_status):
            self.show_message_func(message_type='Error', message_content='LeoAuth was not correctly installed. Please re-install it.')
            sys.exit()
        if(initialise.check_hello_there_func()):
            self.hello_there_status = True
        timeout_time = initialise.check_timeout_func()
        if (timeout_time):
            self.app_timeout_time = timeout_time
        else:
            self.app_timeout_time = 0
        self.app_timed_out_status = False

    def add_resource_func (self) -> (None):
        """
        This function is meant to add the resource that the user inputted to the application.
        """

        # Ask the user for the resource.
        ask_for_resource_response = self.add_resource_dialog()

        # Check if info was returned.
        if (ask_for_resource_response):

            # Grab the resource information.
            issuer, name, secret, totp_algorithm, totp_digits, totp_period = ask_for_resource_response

            # Add the resource.
            add_resource_to_registry_response = add_resource_to_registry.add_resource_to_registry_func(issuer=issuer, name=name, secret=secret, totp_algorithm=totp_algorithm, totp_digits=totp_digits, totp_period=totp_period)

            # Check if an error occurred.
            if (add_resource_to_registry_response["Status"] == 'Error'):
                self.show_message_func(message_type='Error', message_content=add_resource_to_registry_response["Message"])
                return

            # Check if the resource was added.
            elif(add_resource_to_registry_response["Status"] == 'Success'):
                self.show_message_func(message_type='General', message_content='Resource was added successfully.')
                self.refresh_resource_list_func()
                return

    def add_resource_dialog (self) -> (tuple | None):
        """
        This function is meant to ask the user to manually add the secret.

        :return: If the secret and title are provided, a Success Status is returned with the content. If something happens, an error Status is returned.
        :rtype: dict
        """

        # Create the message box.
        dialog_window = QDialog()
        dialog_window_layout = QVBoxLayout()
        dialog_window.setWindowTitle('Add a Secret')
        dialog_window.setWindowIcon(QIcon(self.resource_path_func('_Assets/Icon.png')))

        # Issuer label.
        issuer_label = QLabel()
        issuer_label.setText('Issuer:')
        dialog_window_layout.addWidget(issuer_label)

        # Issuer input.
        resource_issuer_input = QLineEdit()
        resource_issuer_input.setPlaceholderText('Issuer (Optional)...')
        dialog_window_layout.addWidget(resource_issuer_input)

        # Name label.
        name_label = QLabel()
        name_label.setText('Name:')
        dialog_window_layout.addWidget(name_label)

        # Name input.
        resource_name_input = QLineEdit()
        resource_name_input.setPlaceholderText('Name (Required)...')
        dialog_window_layout.addWidget(resource_name_input)

        # Secret label.
        secret_label = QLabel()
        secret_label.setText('Secret:')
        dialog_window_layout.addWidget(secret_label)

        # Secret input.
        secret_input = QLineEdit()
        secret_input.setPlaceholderText('Secret (Required)...')
        dialog_window_layout.addWidget(secret_input)

        # Advanced button.
        advanced_button = QToolButton()
        advanced_button.setText('Advanced (TOTP)')
        advanced_button.setCheckable(True)
        advanced_button.setChecked(False)
        advanced_button.setArrowType(Qt.ArrowType.RightArrow)
        advanced_button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)

        # Advanced information label.
        advanced_info_label = QLabel()
        advanced_info_label.setText('ⓘ')
        advanced_info_label.setToolTip('These settings apply only to standard TOTP secrets. LeoAuth secrets already contain the required parameters and do not require manual configuration.')
        advanced_info_label.setCursor(Qt.CursorShape.WhatsThisCursor)

        # Advanced button layout.
        advanced_button_layout = QHBoxLayout()
        advanced_button_layout.addWidget(advanced_button)
        advanced_button_layout.addWidget(advanced_info_label)
        advanced_button_layout.addStretch()
        dialog_window_layout.addLayout(advanced_button_layout)

        # Advanced widget.
        advanced_widget = QWidget()
        advanced_widget_layout = QVBoxLayout()
        advanced_widget_layout.setContentsMargins(0, 0, 0, 0)
        advanced_widget.setVisible(False)

        # Algorithm label.
        algorithm_label = QLabel()
        algorithm_label.setText('Algorithm:')
        advanced_widget_layout.addWidget(algorithm_label)

        # Algorithm input.
        algorithm_input = QComboBox()
        algorithm_input.addItems(['SHA1', 'SHA256', 'SHA512'])
        algorithm_input.setCurrentText('SHA1')
        advanced_widget_layout.addWidget(algorithm_input)

        # Digits label.
        digits_label = QLabel()
        digits_label.setText('Digits:')
        advanced_widget_layout.addWidget(digits_label)

        # Digits input.
        digits_input = QComboBox()
        digits_input.addItems(['6', '8'])
        digits_input.setCurrentText('6')
        advanced_widget_layout.addWidget(digits_input)

        # Interval label.
        interval_label = QLabel()
        interval_label.setText('Interval:')
        advanced_widget_layout.addWidget(interval_label)

        # Interval input.
        interval_input = QComboBox()
        interval_input.addItems(['15', '30', '60'])
        interval_input.setCurrentText('30')
        advanced_widget_layout.addWidget(interval_input)

        # Set advanced layout.
        advanced_widget.setLayout(advanced_widget_layout)
        dialog_window_layout.addWidget(advanced_widget)

        # Toggle the advanced section.
        def toggle_advanced_func (checked: bool) -> (None):
            advanced_widget.setVisible(checked)
            advanced_button.setArrowType(Qt.ArrowType.DownArrow if (checked) else Qt.ArrowType.RightArrow)
            dialog_window.adjustSize()

        # Connect the advanced button.
        advanced_button.toggled.connect(toggle_advanced_func)

        # Save button.
        save_button = QPushButton()
        save_button.setText('Save')
        save_button.clicked.connect(dialog_window.accept)
        dialog_window_layout.addWidget(save_button)

        # Set layout.
        dialog_window.setLayout(dialog_window_layout)

        # Return the user choice.
        if (dialog_window.exec() == QDialog.DialogCode.Accepted):
            return (resource_issuer_input.text().strip(), resource_name_input.text().strip(), secret_input.text().strip(), algorithm_input.currentText(), int(digits_input.currentText()), int(interval_input.currentText()))
            pass
        return None

    def delete_resource_func (self) -> (None):
        """
        This function is meant to delete the resource.
        """

        # Ask the user for the resource to delete.
        resource_to_delete = self.delete_resource_dialog()

        # Check if a resource was provided.
        if (resource_to_delete):

            # Delete the resource from registry.
            delete_resource_from_registry_response = delete_resource_from_registry.delete_resource_from_registry_func(title=resource_to_delete)

            # Check if an error occurred.
            if (delete_resource_from_registry_response["Status"] == 'Error'):
                self.show_message_func(message_type='Error', message_content=delete_resource_from_registry_response["Message"])
                return

            # Show the user a success message.
            self.show_message_func(message_type='General', message_content=f'{resource_to_delete} was deleted.')

            # Refresh the resources list.
            self.refresh_resource_list_func()
            return

    def delete_resource_dialog (self) -> (str | None):
        """
        This function is meant to ask the user the resource they want to delete.

        :param: If the user selects the resource that they want to return, the title is returned.
        :type: str
        """

        # Create the message box.
        dialog_window = QDialog()
        dialog_window_layout = QVBoxLayout()
        dialog_window.setWindowTitle('Delete a Resource')
        dialog_window.setWindowIcon(QIcon(self.resource_path_func('_Assets/Icon.png')))

        # Set title label.
        resource_label = QLabel()
        resource_label.setText('Resource:')
        resource_label.setAlignment(Qt.AlignCenter)
        dialog_window_layout.addWidget(resource_label)

        # Set title input.
        resource_title = QComboBox()
        resource_title.addItem('Select a Resource')
        resource_title.setCurrentIndex(0)
        resource_title.setToolTip('Select a resource to delete.')
        dialog_window_layout.addWidget(resource_title)

        # Update the resource list.
        resource_title.clear()
        resource_title.addItem('Select a Resource')
        resource_title.setCurrentIndex(0)
        resourcesList = list_resources.list_resources_func()
        if (resourcesList):
            resource_title.addItems(resourcesList)

        # Set delete button.
        delete_button = QPushButton()
        delete_button.setText('Delete')
        delete_button.clicked.connect(dialog_window.accept)
        dialog_window_layout.addWidget(delete_button)

        # Set layout.
        dialog_window.setLayout(dialog_window_layout)

        # Return the user choice.
        if (dialog_window.exec() == QDialog.DialogCode.Accepted):
            return resource_title.currentText()
        return None

    def generate_password_func (self, resource_text=None):
        """
        This function is meant to generate the password.
        """

        # Reset the values.
        self.password_timer.stop()
        self.password_countdown.setValue(0)
        self.password_countdown.setFormat('%v seconds remaining')
        self.main_password_input.clear()

        # Grab the current resource name.
        resource_name = self.main_resource_selector.currentText()

        # Ignore the placeholder.
        if (resource_name == 'Select a Resource' or not resource_name):
            return

        # Check if Windows Hello authentication is required.
        if (self.hello_there_status and (self.app_first_launch_status or self.app_timed_out_status)):

            # Request Windows Hello authentication.
            if (not self.call_windows_hello_func()):

                # Reset the resource selector.
                self.main_resource_selector.setCurrentIndex(0)
                return

            # Reset the authentication statuses.
            self.app_first_launch_status = False
            self.app_timed_out_status = False

        # Start the timeout timer if the resource selection changed.
        if (resource_text is not None):
            self.start_timeout_func()

        # Generate the password.
        create_password_response = create_password.create_password_func(resource_name=resource_name)

        # Check if an error occurred.
        if (create_password_response["Status"]=='Error'):
            self.show_message_func(message_type='Error', message_content=create_password_response["Message"])
            return

        # Grab the password information.
        generated_password = create_password_response["Password"]
        seconds_till_expiry = create_password_response["Expiry"]

        # Show the password.
        self.main_password_input.setText(generated_password)

        # Set the countdown.
        self.password_expiry_time = int(time.time()) + seconds_till_expiry
        self.password_countdown.setRange(0, seconds_till_expiry)
        self.password_countdown.setValue(seconds_till_expiry)
        self.password_timer.start(100)

    def update_countdown_func (self):

        # Calculate the remaining seconds.
        remaining_time = self.password_expiry_time - int(time.time())

        # Reset the countdown.
        if (remaining_time <= 0):
            self.password_timer.stop()
            self.generate_password_func()
            return

        # Set the countdown format.
        if (remaining_time > 86400):
            self.password_countdown.setFormat(f'{remaining_time / 86400:.2f} days remaining')
        elif (remaining_time > 3600):
            self.password_countdown.setFormat(f'{remaining_time / 3600:.2f} hours remaining')
        elif (remaining_time > 60):
            self.password_countdown.setFormat(f'{remaining_time / 60:.2f} minutes remaining')
        else:
            self.password_countdown.setFormat('%v seconds remaining')

        # Update the countdown bar.
        self.password_countdown.setValue(remaining_time)

    def refresh_resource_list_func (self):
        """ This function is meant to refresh the main resources list. """

        # Reset the main resources selector.
        self.main_resource_selector.clear()
        self.main_resource_selector.addItem('Select a Resource')
        self.main_resource_selector.setCurrentIndex(0)

        # Grab the list of resources that are saved.
        resources_list = list_resources.list_resources_func()
        if (resources_list):
            self.main_resource_selector.addItems(resources_list)

    def copy_password_func (self, event):
        """
        This function coppies the password and alerts the user.
        """

        # Grab the generated password.
        password = self.main_password_input.text()

        # Check if a password exists.
        if (password and password != "Copied!"):

            # Copy the password to the clipboard.
            QApplication.clipboard().setText(password)

            # Display the confirmation.
            self.main_password_input.setText("Copied!")

            # Define the password restoration function.
            def restore_password_func():

                # Check if the confirmation is still displayed.
                if (self.main_password_input.text() == "Copied!"):

                    # Restore the password.
                    self.main_password_input.setText(password)

            # Restore the password after two seconds.
            QTimer.singleShot(2000, restore_password_func)

    def start_timeout_func (self):
        """
        This function is meant to start the timeout timer.
        """

        # Stop the existing timer.
        self.resource_timeout_timer.stop()

        # Check if timeout is enabled.
        if (self.app_timeout_time and self.main_resource_selector.currentIndex() > 0):

            # Start the timer in milliseconds.
            self.resource_timeout_timer.start(self.app_timeout_time * 60 * 1000)

    def reset_after_timeout_func (self):
        """
        This function is meant to reset the app after timeout.
        """

        # Set the timeout status.
        self.app_timed_out_status = True

        # Reset the resource selector.
        self.main_resource_selector.setCurrentIndex(0)

    def about_leoauth_dialog (self):
        """
        This function is meant to create the dialog box for the about LeoAuth button.
        """

        # Create the message box.
        dialog_window = QDialog(self)
        dialog_window_layout = QVBoxLayout()
        dialog_window.setWindowTitle('About LeoAuth')
        dialog_window.setMinimumWidth(200)
        dialog_window.setWindowIcon(QIcon(self.resource_path_func('_Assets/Icon.png')))

        # About content.
        about_content = QLabel()
        about_content.setText(
            f'<h2>LeoAuth</h2>'
            f'<p>Version {self.APP_VERSION}</p>'
            '<p>Developed and maintained by <b>LeoManage</b>.</p>'
            '<p>Copyright &copy; 2026 LeoManage.</p>'
            '<p>All rights reserved.</p>'
        )
        about_content.setWordWrap(True)
        about_content.setAlignment(Qt.AlignCenter)
        dialog_window_layout.addWidget(about_content)

        # LeoManage site.
        leomanage_button = QPushButton('LeoManage.com')
        leomanage_button.clicked.connect(lambda: webbrowser.open('https://leomanage.com'))
        dialog_window_layout.addWidget(leomanage_button)

        # Okay button.
        okay_button = QPushButton('Okay')
        okay_button.clicked.connect(lambda: dialog_window.close())
        dialog_window_layout.addWidget(okay_button)

        # Set layout.
        dialog_window.setLayout(dialog_window_layout)
        dialog_window.exec()

    def call_windows_hello_func (self) -> (bool):
        """
        This function is meant to call Windows Hello.

        :return: If Windows Hello passes, True is returned. If not, False is returned.
        :rtype: bool
        """

        import subprocess

        try:

            # Call hello there and return the status.
            executable_path = self.resource_path_func(r"_Hello\hello_there.exe")
            result = subprocess.run([executable_path])
            return result.returncode == 0

        # Check if an error occurred.
        except OSError:
            return False

    def show_message_func (self, message_type: str, message_content: str) -> (bool | None):
        """
        This function is meant to show the user a message.

        :param message_type: The message box type. The types are: Error, General, or Question.
        :type message_type: str

        :param provided_content: The message content.
        :type provided_content: str

        :return: If the message type is a Question, a boolean is returned. If not, None is returned.
        :rtype: bool, None
        """

        # Create a message box and set the type.
        message_window = QMessageBox()
        if (message_type == 'Error'):
            message_window.setIcon(QMessageBox.Critical)
            message_window.setWindowTitle("Error")
            message_window.setStandardButtons(QMessageBox.Ok)
        elif (message_type == 'General'):
            message_window.setIcon(QMessageBox.Information)
            message_window.setWindowTitle("Notice")
            message_window.setStandardButtons(QMessageBox.Ok)
        else:
            message_window.setIcon(QMessageBox.Question)
            message_window.setWindowTitle('Question')
            message_window.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        message_window.setWindowIcon(QIcon(self.resource_path_func('_Assets/Icon.png')))
        message_window.setText(message_content)

        # Return a bool or None depending on the type.
        if (message_type == 'Error' or message_type == 'General'):
            message_window.exec()
            return None
        else:
            result = message_window.exec()
            if result == QMessageBox.Yes:
                return True
            return False

    def resource_path_func (self, relative_path):
        """ This function is meant to get the absolute path to the needed resource. """

        # Grab the base path of the application.
        base_path = os.path.dirname(os.path.abspath(__file__))

        # Combine the base path with the relative path.
        return os.path.join(base_path, relative_path)

if __name__ == "__main__":
    
    # Create the argument parser.
    import argparse
    parser = argparse.ArgumentParser(description="LeoAuth CLI")

    # Define the available commands.
    commands = parser.add_mutually_exclusive_group()

    commands.add_argument("--add", action="store_true")
    commands.add_argument("--remove", action="store_true")
    commands.add_argument("--list", action="store_true")
    commands.add_argument("--info", action="store_true")
    commands.add_argument("--timeout", type=int, choices=range(0, 61), metavar="MINUTES")
    commands.add_argument("--hello", choices=["on", "off"])

    # Define the additional arguments.
    parser.add_argument("--title", type=str)
    parser.add_argument("--name", type=str)
    parser.add_argument("--issuer", type=str)
    parser.add_argument("--secret", type=str)
    parser.add_argument("--algorithm", type=str)
    parser.add_argument("--digits", type=int)
    parser.add_argument("--period", type=int)

    # Parse the provided arguments.
    args = parser.parse_args()

    # Check whether arguments were provided.
    if (len(sys.argv) > 1):

        # Add a resource.
        if (args.add):
            if (not args.name or not args.secret):
                parser.error("--add requires --name and --secret")
            from _Functions._Resources import add_resource_to_registry
            print(add_resource_to_registry.add_resource_to_registry_func(issuer=args.issuer, name=args.name, secret=args.secret, totp_algorithm=args.algorithm, totp_digits=args.digits, totp_period=args.period))

        # Remove a resource.
        elif (args.remove):
            if (not args.title):
                parser.error("--remove requires --title")
            from _Functions._Resources import delete_resource_from_registry
            print(delete_resource_from_registry.delete_resource_from_registry_func(title=args.title))

        # List the resources.
        elif (args.list):
            from _Functions._Resources import list_resources
            print({'Status': 'Success', 'Resources': list_resources.list_resources_func()})
            
        # Display application information.
        elif (args.info):
            from _Functions import initialise
            print(initialise.grab_app_information_func())

        # Configure the timeout.
        elif (args.timeout is not None):
            from _Functions import initialise
            print(initialise.set_timeout_func(time_out=args.timeout))

        # Configure Windows Hello.
        elif (args.hello is not None):
            from _Functions import initialise
            print(initialise.set_hello_there_func(args.hello))

        else:
            parser.error("No valid command provided.")

        # Exit the application.
        sys.exit(0)

    # Prevent multiple instances of LeoAuth.
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

    kernel32.CreateMutexW.argtypes = [
        wintypes.LPVOID,
        wintypes.BOOL,
        wintypes.LPCWSTR
    ]
    kernel32.CreateMutexW.restype = wintypes.HANDLE
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL

    mutex = kernel32.CreateMutexW(
        None,
        False,
        "Local\\LeoManage.LeoAuth"
    )

    # Grab the mutex creation status.
    mutex_status = ctypes.get_last_error()

    # Check if the mutex could not be created.
    if (not mutex):
        raise ctypes.WinError(mutex_status)

    # Check if LeoAuth is already running.
    if (mutex_status == 183):
        kernel32.CloseHandle(mutex)
        sys.exit(0)

    try:

        # Create an instance of QApplication.
        app = QApplication(sys.argv)

        # Create an instance of the MainWindow.
        main_window = MainWindow()

        # Show the main window.
        main_window.show()

        # Execute the application's event loop.
        sys.exit(app.exec())

    finally:

        # Release the mutex.
        kernel32.CloseHandle(mutex)