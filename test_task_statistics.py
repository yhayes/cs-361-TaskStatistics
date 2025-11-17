import zmq
import json
import time


def send_request(socket, request):
    """
    Send a request and return response
    """
    # send request
    request_json = json.dumps(request)
    print(f"Sending request: {request_json}")
    socket.send_string(request_json)

    # receive response
    response_json = socket.recv_string()
    print(f"Received response: {response_json}")
    response = json.loads(response_json)

    return response


def test_summary_stats(socket):
    """
    Get summary statistics (total task count)
    """
    print("\n" + "=" * 70)
    print("TEST 1: Summary Statistics (Total Task Count)")
    print("=" * 70)

    request = {
        "stat_type": "summary"
    }

    response = send_request(socket, request)

    # check response
    if "error" in response:
        print(f" Error: {response['error']}")
    else:
        print(f" Total tasks: {response['total_tasks']}")

    print()


def test_detail_stats(socket):
    """
    Get detail statistics (description coverage)
    """
    print("\n" + "=" * 70)
    print("TEST 2: Detail Statistics (Description Coverage)")
    print("=" * 70)

    request = {
        "stat_type": "details"
    }

    response = send_request(socket, request)

    # check response
    if "error" in response:
        print(f" Error: {response['error']}")
    else:
        print(f" Total tasks: {response['total_tasks']}")
        print(f" Tasks with description: {response['with_description']}")
        print(f" Tasks without description: {response['without_description']}")
        print(f" Coverage percentage: {response['coverage_percentage']}%")

    print()


def test_custom_file(socket):
    """
    Use custom tasks file path
    """
    print("\n" + "=" * 70)
    print("TEST 3: Custom Tasks File Path")
    print("=" * 70)

    request = {
        "stat_type": "summary",
        "tasks_file": "tasks.json"  # specify the file
    }

    response = send_request(socket, request)

    # check response
    if "error" in response:
        print(f" Error: {response['error']}")
    else:
        print(f" Successfully read from specified file")
        print(f" Total tasks: {response['total_tasks']}")

    print()


def test_invalid_stat_type(socket):
    """
    Invalid stat_type (error handling)
    """
    print("\n" + "=" * 70)
    print("TEST 4: Invalid stat_type (Error Handling)")
    print("=" * 70)

    request = {
        "stat_type": "invalid_type"
    }

    response = send_request(socket, request)

    # check error response
    if "error" in response:
        print(f" Error handled correctly: {response['error']}")
    else:
        print(f" Expected error but got: {response}")

    print()


def test_missing_file(socket):
    """
    Non-existent tasks file (error handling)
    """
    print("\n" + "=" * 70)
    print("TEST 5: Non-existent Tasks File (Error Handling)")
    print("=" * 70)

    request = {
        "stat_type": "summary",
        "tasks_file": "nonexistent.json"
    }

    response = send_request(socket, request)

    # check error response
    if "error" in response:
        print(f" Error handled correctly: {response['error']}")
    else:
        print(f" Expected error but got: {response}")

    print()


def test_default_behavior(socket):
    """
    Default behavior (no stat_type specified)
    """
    print("\n" + "=" * 70)
    print("TEST 6: Default Behavior (No stat_type specified)")
    print("=" * 70)

    request = {}  # empty request -> should default to summary

    response = send_request(socket, request)

    # check response defaults to summary
    if "error" in response:
        print(f" Error: {response['error']}")
    elif response.get("stat_type") == "summary":
        print(f" Correctly defaulted to 'summary' stat_type")
        print(f" Total tasks: {response['total_tasks']}")
    else:
        print(f" Expected summary but got: {response}")

    print()


def test_invalid_json(socket):
    """
    Invalid JSON (error handling)
    """
    print("\n" + "=" * 70)
    print("TEST 7: Invalid JSON (Error Handling)")
    print("=" * 70)

    # send invalid JSON
    invalid_json = "{this is not valid json}"
    print(f"Sending invalid JSON: {invalid_json}")
    socket.send_string(invalid_json)

    response_json = socket.recv_string()
    print(f"Received response: {response_json}")
    response = json.loads(response_json)

    # check error response
    if "error" in response:
        print(f" Error handled correctly: {response['error']}")
    else:
        print(f" Expected error but got: {response}")

    print()


def main():
    """
    Main test runner.
    """
    print("=" * 70)
    print("Task Statistics Microservice - Test Program")
    print("=" * 70)
    print("This program will test all functionality of the microservice.")
    print("Make sure the microservice is running on port 5557.")
    print()

    # create ZeroMQ context and socket
    context = zmq.Context()
    socket = context.socket(zmq.REQ)

    # connect to microservice
    port = 5557
    socket.connect(f"tcp://localhost:{port}")

    print(f"Connected to Task Statistics microservice on port {port}")

    try:
        # run all tests
        test_summary_stats(socket)
        time.sleep(0.5)

        test_detail_stats(socket)
        time.sleep(0.5)

        test_custom_file(socket)
        time.sleep(0.5)

        test_invalid_stat_type(socket)
        time.sleep(0.5)

        test_missing_file(socket)
        time.sleep(0.5)

        test_default_behavior(socket)
        time.sleep(0.5)

        test_invalid_json(socket)

        # print summary
        print("\n" + "=" * 70)
        print("ALL TESTS COMPLETED")
        print("=" * 70)
        print("Review the output above to verify all tests passed.")
        print()

    except Exception as e:
        print(f"\n Test failed with error: {str(e)}")
        print("Make sure the Task Statistics microservice is running!")

    finally:
        socket.close()
        context.term()


if __name__ == "__main__":
    main()
