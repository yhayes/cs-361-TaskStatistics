# Task Statistics Microservice

A standalone microservice that provides statistics about tasks stored in a JSON file. This service analyzes task data to provide useful metrics like total task count and task description coverage.

## Overview

This microservice reads a `tasks.json` file and provides two types of statistics:
1. **Summary Statistics**: Total count of tasks
2. **Detail Statistics**: Breakdown of tasks with/without descriptions and coverage percentage

## Communication

- **Protocol**: ZeroMQ REQ-REP (Request-Reply) pattern
- **Port**: 5557
- **Message Format**: JSON

## Features

- Get total task count
- Analyze task description coverage
- Calculate percentage of tasks with descriptions
- Support for custom tasks file paths
- Comprehensive error handling
- Fast response times (< 1 second for up to 1000 tasks)

## Requirements

```
python 3.x
pyzmq
```

Install dependencies:
```bash
pip install pyzmq --break-system-packages
```

## Usage

### Starting the Microservice

```bash
python task_statistics_service.py
```

The service will start and display:
```
============================================================
Task Statistics Microservice
============================================================
Status: Running
Port: 5557
Stat types: summary, details
Waiting for requests...
Press Ctrl+C to stop
============================================================
```

### Request Format

All requests must be sent as JSON strings via ZeroMQ.

#### Summary Statistics Request

```json
{
    "stat_type": "summary",
    "tasks_file": "tasks.json"
}
```

**Parameters:**
- `stat_type` (string, required): Type of statistics to return. Use `"summary"` for total count.
- `tasks_file` (string, optional): Path to tasks JSON file. Defaults to `"tasks.json"`.

#### Details Statistics Request

```json
{
    "stat_type": "details",
    "tasks_file": "tasks.json"
}
```

**Parameters:**
- `stat_type` (string, required): Type of statistics to return. Use `"details"` for coverage analysis.
- `tasks_file` (string, optional): Path to tasks JSON file. Defaults to `"tasks.json"`.

### Response Format

#### Summary Response

```json
{
    "stat_type": "summary",
    "total_tasks": 4
}
```

#### Details Response

```json
{
    "stat_type": "details",
    "total_tasks": 4,
    "with_description": 3,
    "without_description": 1,
    "coverage_percentage": 75.0
}
```

#### Error Response

```json
{
    "error": "Tasks file not found: nonexistent.json"
}
```

## Example Usage

### Python Client Example

```python
import zmq
import json

# Create ZeroMQ context and socket
context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect("tcp://localhost:5557")

# Request summary statistics
request = {
    "stat_type": "summary"
}
socket.send_string(json.dumps(request))
response = json.loads(socket.recv_string())

print(f"Total tasks: {response['total_tasks']}")

# Request detail statistics
request = {
    "stat_type": "details"
}
socket.send_string(json.dumps(request))
response = json.loads(socket.recv_string())

print(f"Tasks with description: {response['with_description']}")
print(f"Coverage: {response['coverage_percentage']}%")

# Clean up
socket.close()
context.term()
```

## Testing

A comprehensive test program is provided to verify all functionality:

```bash
# In one terminal, start the microservice
python task_statistics_service.py

# In another terminal, run the test program
python test_task_statistics.py
```

The test program covers:
1. Summary statistics
2. Detail statistics
3. Custom file paths
4. Invalid stat_type error handling
5. Missing file error handling
6. Default behavior
7. Invalid JSON error handling

## Tasks File Format

The microservice expects a JSON file with an array of task objects:

```json
[
  {
    "title": "Task 1",
    "description": "This task has a description"
  },
  {
    "title": "Task 2",
    "description": ""
  },
  {
    "title": "Task 3",
    "description": "Another description"
  }
]
```

### Description Coverage Rules

A task is considered to have a description if:
- The `description` field exists
- The value is not `null`
- The value is not an empty string (`""`)
- The value is not only whitespace


## Performance

- Response time: < 1 second for up to 1000 tasks
- Handles empty task lists gracefully
- Efficient file reading and JSON parsing
