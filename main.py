from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QPushButton, QWidget, QLineEdit, QFileDialog, QDialog, QLabel, QMessageBox, QInputDialog, QComboBox, QProgressBar
from PySide6.QtGui import QAction, QIcon
from PySide6.QtCore import Qt, QTimer
import sys, webbrowser, os, re, time
from _Functions._Resources import add_resource_to_registry, list_resources
from _Functions._Password import create_password
from _Functions._Resources import delete_resource_from_registry
from _Functions import initialise_app

class MainWindow(QMainWindow):

    def __init__ (self):
        super().__init__()

        # Set static information.
        self.APP_VERSION = '0.1.0'

        # Create the main window.
        self.create_main_window()

    def create_main_window (self):
        """
        This is the main file meant to construct the entire application window, buttons, and inputs.
        """

        # Create the main window.
        self.setWindowTitle("LeoAuth")
        self.setWindowIcon(QIcon(self.resource_path('MIcon.png'))) # TEMP
        self.setWindowFlags(Qt.Window | Qt.MSWindowsFixedSizeDialogHint)
        self.setMinimumWidth(300)
        layout = QVBoxLayout()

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
        self.resource_timeout_timer.timeout.connect(lambda: self.main_resource_selector.setCurrentIndex(0))
        self.main_resource_selector.currentIndexChanged.connect(self.start_timeout_func)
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
        self.password_timer.timeout.connect(self.updateCountdownFunc)
        layout.addWidget(self.password_countdown)

        # Set the window widget.
        central_widget = QWidget()
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)

        # Refresh the resources.
        self.refresh_resource_list_func()

        # Initialise the application.
        print(initialise_app.initialise_app_func(app_version=self.APP_VERSION))

    def add_resource_func (self) -> (None):
        """
        This function is meant to add the resource that the user inputted to the application.
        """

        # Ask the user for the resource.
        ask_for_resource_response = self.add_resource_dialog()

        # Check if info was returned.
        if (ask_for_resource_response):

            # Grab the title and secret.
            title, secret = ask_for_resource_response

            # Add the resource.
            add_resource_to_registry_response = add_resource_to_registry.add_resource_to_registry_func(title=title, secret=secret)

            # Check if an error occurred.
            if (add_resource_to_registry_response["Status"] == 'Error'):
                self.show_message_func(message_type='Error', message_content=add_resource_to_registry_response["Message"])
                return

            # Refresh the resources.
            self.refresh_resource_list_func()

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
        dialog_window.setWindowIcon(QIcon(self.resource_path('MIcon.png'))) # TEMP

        # Title label.
        title_label = QLabel()
        title_label.setText('Title:')
        title_label.setAlignment(Qt.AlignCenter)
        dialog_window_layout.addWidget(title_label)

        # Title input.
        resource_title_input = QLineEdit()
        resource_title_input.setPlaceholderText('Name...')
        dialog_window_layout.addWidget(resource_title_input)

        # Secret label.
        secret_label = QLabel()
        secret_label.setText('Secret:')
        secret_label.setAlignment(Qt.AlignCenter)
        dialog_window_layout.addWidget(secret_label)

        # Secret input.
        secret_input = QLineEdit()
        secret_input.setPlaceholderText('Secret...')
        dialog_window_layout.addWidget(secret_input)

        # Save button.
        save_button = QPushButton()
        save_button.setText('Save')
        save_button.clicked.connect(dialog_window.accept)
        dialog_window_layout.addWidget(save_button)

        # Set layout.
        dialog_window.setLayout(dialog_window_layout)

        # Return the user choice.
        if (dialog_window.exec() == QDialog.DialogCode.Accepted):
            return (resource_title_input.text(), secret_input.text())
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
        dialog_window.setWindowTitle('Add a Secret')
        dialog_window.setWindowIcon(QIcon(self.resource_path('MIcon.png'))) # TEMP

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

    def generate_password_func (self):
        """
        This function is meant to generate the password.
        """

        # Clear the values.
        self.password_timer.stop()
        self.password_countdown.setValue(0)
        self.main_password_input.clear()

        # Grab the current resource name.
        resource_name = self.main_resource_selector.currentText()

        # Ignore the placeholder.
        if (resource_name == 'Select a Resource' or not resource_name):
            return

        # Check if windows hello is required.
        windows_hello_lock = True
        if (windows_hello_lock):
            if (self.windows_hello_func()):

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
            else:
                self.password_countdown.setValue(0)

    def updateCountdownFunc (self):

        # Calculate the remaining seconds.
        remaining_time = self.password_expiry_time - int(time.time())

        # Reset the countdown.
        if (remaining_time <= 0):
            self.password_timer.stop()
            self.generate_password_func()
            return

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
        This function is meant to start the timout timer.
        """

        # Stop the existing timer.
        self.resource_timeout_timer.stop()

        # Grab the configured timeout.
        timeout = initialise_app.check_timeout_func()

        # Check if timeout is enabled and a resource is selected.
        if (initialise_app is not None and self.main_resource_selector.currentIndex() != 0):

            # Start the timer in milliseconds.
            self.resource_timeout_timer.start(timeout * 60 * 1000)

    def about_leoauth_dialog (self):
        """
        This function is meant to create the dialog box for the about leo auth button.
        """

        # Create the message box.
        aboutMSGBox = QDialog()

        # Set the layout of the message box.
        aboutMSGBoxLayout = QVBoxLayout()

        # Set the dialog window title.
        aboutMSGBox.setWindowTitle('About LeoAuth')

        # Set the window icon.
        aboutMSGBox.setWindowIcon(QIcon(self.resource_path('MIcon.png')))

        # Set first line of text.
        aboutMSGBoxText = QLabel()

        # Set the text.
        aboutMSGBoxText.setText(f'<p>LeoAuth V.{self.APP_VERSION}</p>')

        # Align all the text to the center.
        aboutMSGBoxText.setAlignment(Qt.AlignCenter)

        # Add the first line of text to the message box.
        aboutMSGBoxLayout.addWidget(aboutMSGBoxText)

        # Create leomanage button.
        leomanageButton = QPushButton('LeoManage.com')

        # If the user clicks on the leomanage button, show them my site!
        leomanageButton.clicked.connect(lambda: webbrowser.open('https://leomanage.com'))

        # Set the leomanage button to the layout.
        aboutMSGBoxLayout.addWidget(leomanageButton)

        # Create an okay button.
        okayMSGBoxButton = QPushButton('Okay')

        # If the user selects okay, close the message box.
        okayMSGBoxButton.clicked.connect(lambda: aboutMSGBox.close())

        # Set the okay message box button to the layout.
        aboutMSGBoxLayout.addWidget(okayMSGBoxButton)

        # Set the chosen layout to the about message box.
        aboutMSGBox.setLayout(aboutMSGBoxLayout)

        # Execute the message box.
        aboutMSGBox.exec()

    def windows_hello_func (self) -> (bool):
        """
        This function is meant to call Windows Hello.

        :return: If Windows Hello passes, True is returned. If not, False is returned.
        :rtype: bool
        """

        import subprocess

        try:

            # Grab the executable path.
            executablePath = self.resource_path(r"_Hello\hello_there.exe")

            # Request Windows Hello authentication.
            result = subprocess.run([executablePath])

            # Return the authentication status.
            return result.returncode == 0

        except OSError:

            # Return False.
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

        # Create a message box.
        messageWindow = QMessageBox()

        # Check if the message type is an error.
        if (message_type == 'Error'):
            
            # Set the type message type as an critical.
            messageWindow.setIcon(QMessageBox.Critical)

            # Set the window title.
            messageWindow.setWindowTitle("Error")

            # Add an okay button.
            messageWindow.setStandardButtons(QMessageBox.Ok)

        # Else check if the message type is general.
        elif (message_type == 'General'):

            # Set the type message type as an information.
            messageWindow.setIcon(QMessageBox.Information)

            # Set the window title.
            messageWindow.setWindowTitle("Notice")

            # Add an okay button.
            messageWindow.setStandardButtons(QMessageBox.Ok)

        # Else check if the message type is question.
        else:

            # Set the type message type as a question.
            messageWindow.setIcon(QMessageBox.Question)

            # Set window title.
            messageWindow.setWindowTitle('Question')

            # Create a yes and no buttons.
            messageWindow.setStandardButtons(QMessageBox.Yes | QMessageBox.No)

        # Set the window icon.
        messageWindow.setWindowIcon(QIcon(self.resource_path('MIcon.png')))

        # Set the content of the message box.
        messageWindow.setText(message_content)

        # Check if the message type is not a question.
        if (message_type == 'Error' or message_type == 'General'):
                
            # Execute the error message.
            messageWindow.exec()

            # Return None.
            return None

        # Else, it is a question.
        else:

            # Execute the message box.
            result = messageWindow.exec()

            # Check which button was clicked
            if result == QMessageBox.Yes:
                
                # Return True.
                return True
            
            # Return False.
            return False

    def resource_path (self, relativePath):
        """ This function is meant to get the absolute path to the needed resource."""
        try:
            # This is used to correctly locate files packaged with the executable.
            basePath = sys._MEIPASS

        # If not running as a PyInstaller bundled executable
        except Exception:

            # fallback to the current directory as the base path.
            basePath = os.path.abspath(".")

        # Combine the base path with the relative path to get the absolute path to the resource.
        return os.path.join(basePath, relativePath)

if __name__ == "__main__":

    # Create an instance of QApplication.
    app = QApplication(sys.argv)

    # Create an instance of the MainWindow.
    main_window = MainWindow()

    # Show the main window.
    main_window.show()

    # Execute the application’s event loop.
    sys.exit(app.exec())