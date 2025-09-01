import subprocess
import time

def run_test():
    """
    Runs the Wikipedia tool with a set of predefined inputs to test its functionality.
    """
    process = subprocess.Popen(
        ['python', '-m', 'wikipedia_tool.main'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    # Provide input to the application
    inputs = [
        'en',      # Language
        '1',       # Search Articles
        'Python',  # Search Query
        'n',       # Don't save PDF
        '2',       # Get Article Summary
        '1',       # Select first article from search
        'n',       # Don't save PDF
        '10'       # Exit
    ]

    try:
        # Send inputs to the process
        stdout, stderr = process.communicate('\n'.join(inputs) + '\n', timeout=15)

        print("--- STDOUT ---")
        print(stdout)
        print("--- STDERR ---")
        if stderr:
            print(stderr)

        if "Welcome to the Wikipedia CLI Tool!" in stdout and "Goodbye!" in stdout and not stderr:
            print("Test PASSED: Application ran and exited gracefully.")
        else:
            print("Test FAILED: Application did not run as expected.")

    except subprocess.TimeoutExpired:
        print("Test FAILED: Timeout expired.")
        process.kill()
        stdout, stderr = process.communicate()
        print("--- STDOUT ---")
        print(stdout)
        print("--- STDERR ---")
        if stderr:
            print(stderr)
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    run_test()
