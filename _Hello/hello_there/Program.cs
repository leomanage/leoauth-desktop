using System;
using System.Windows.Forms;
using Windows.Security.Credentials.UI;

class Program
{
    [STAThread]
    static int Main ()
    {
        // Set the default authentication status.
        int authenticationStatus = 1;

        // Initialise the application.
        Application.EnableVisualStyles();

        // Create the parent window.
        using Form window = new Form();

        // Configure the window.
        window.Text = "LeoAuth";
        window.Width = 300;
        window.Height = 100;
        window.TopMost = true;
        window.StartPosition = FormStartPosition.CenterScreen;
        window.ShowInTaskbar = false;

        // Make the parent window invisible.
        window.Opacity = 0;

        // Request authentication when the window opens.
        window.Shown += async (sender, args) =>
        {
            try
            {
                // Activate the window.
                window.Activate();

                // Request Windows Hello authentication.
                var result = await UserConsentVerifierInterop
                    .RequestVerificationForWindowAsync(
                        window.Handle,
                        "Authenticate to access LeoAuth."
                    );

                // Check if authentication succeeded.
                if (result == UserConsentVerificationResult.Verified)
                {
                    authenticationStatus = 0;
                }
            }
            catch (Exception)
            {
                authenticationStatus = 1;
            }
            finally
            {
                // Close the window.
                window.Close();
            }
        };

        // Start the application.
        Application.Run(window);

        // Return the authentication status.
        return authenticationStatus;
    }
}
