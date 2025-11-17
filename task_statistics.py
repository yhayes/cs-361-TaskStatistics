import zmq
import json
import os


def load_tasks(tasks_file):
    """
    Load tasks from the JSON file
    """
    if not os.path.exists(tasks_file):
        return None, f"Tasks file not found: {tasks_file}"

    try:
        with open(tasks_file, 'r') as f:
            tasks = json.load(f)
            return tasks, None
    except json.JSONDecodeError as e:
        return None, f"Invalid JSON in tasks file: {str(e)}"
    except Exception as e:
        return None, f"Error reading tasks file: {str(e)}"


def calculate_summary_stats(tasks):
    """
    Calculate summary statistics (total task count)
    """
    return {
        "stat_type": "summary",
        "total_tasks": len(tasks)
    }


def calculate_detail_stats(tasks):
    """
    Calculate detail statistics
    A task has a description if the description field exists,
    is not None, empty string, or just whitespace
    """
    total = len(tasks)
    with_description = 0

    for task in tasks:
        # check description exists
        desc = task.get("description", "")
        if desc and isinstance(desc, str) and desc.strip():
            with_description += 1

    without_description = total - with_description

    # calculate percentage
    coverage_percentage = (with_description / total * 100.0) if total > 0 else 0.0

    return {
        "stat_type": "details",
        "total_tasks": total,
        "with_description": with_description,
        "without_description": without_description,
        "coverage_percentage": round(coverage_percentage, 2)
    }

def process_request(request_data):
    """
    Process request and return response
    """
    # get stat type (but default to summary)
    stat_type = request_data.get("stat_type", "summary").lower()

    # validate stat_type
    if stat_type not in ["summary", "details"]:
        return {
            "error": f"Invalid stat_type: '{stat_type}'. Valid options: 'summary', 'details'"
        }

    # get tasks file path (but default to "tasks.json")
    tasks_file = request_data.get("tasks_file", "tasks.json")

    # load tasks
    tasks, error = load_tasks(tasks_file)
    if error:
        return {"error": error}

    # calculate requested statistics
    if stat_type == "summary":
        return calculate_summary_stats(tasks)
    elif stat_type == "details":
        return calculate_detail_stats(tasks)


def main():
    """
    Main service loop that sets up ZeroMQ and
    listens for statistics requests.
    """
    # create ZeroMQ context and socket
    context = zmq.Context()
    socket = context.socket(zmq.REP)

    # bind to port 5557
    port = 5557
    socket.bind(f"tcp://*:{port}")

    # print startup information
    print("=" * 60)
    print("Task Statistics Microservice")
    print("=" * 60)
    print(f"Status: Running")
    print(f"Port: {port}")
    print(f"Stat types: summary, details")
    print(f"Waiting for requests...")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    print()

    request_count = 0

    try:
        while True:
            # wait for request from client
            message = socket.recv_string()
            request_count += 1

            print(f"[Request #{request_count}] Received: {message}")

            try:
                # parse JSON request
                request = json.loads(message)

                # process request
                response = process_request(request)

                # send JSON response
                response_json = json.dumps(response)
                socket.send_string(response_json)

                print(f"[Request #{request_count}] Sent: {response_json}")
                print()

            except json.JSONDecodeError as e:
                # handle invalid JSON
                error_response = {
                    "error": f"Invalid JSON: {str(e)}"
                }
                socket.send_string(json.dumps(error_response))
                print(f"[Request #{request_count}] Error: Invalid JSON")
                print()

            except Exception as e:
                # handle other errors
                error_response = {
                    "error": f"Server error: {str(e)}"
                }
                socket.send_string(json.dumps(error_response))
                print(f"[Request #{request_count}] Error: {str(e)}")
                print()

    except KeyboardInterrupt:
        print("\n" + "=" * 60)
        print("Shutting down Task Statistics service...")
        print(f"Total requests processed: {request_count}")
        print("=" * 60)

    finally:
        socket.close()
        context.term()


if __name__ == "__main__":
    main()






