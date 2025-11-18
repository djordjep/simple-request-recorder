# Simple HTTP Request and Response Recorder

This tool is a simple command-line HTTP proxy that allows you to inspect raw HTTP requests sent from a client application, along with the corresponding raw HTTP responses from the server.

It's useful for debugging API integrations, especially in environments where requests are assembled by complex client-side libraries or frameworks, making it hard to see what is actually being sent over the wire.

## Features

-   **HTTP Proxy**: Acts as a simple HTTP proxy.
-   **Host Filtering**: You can specify a hostname to filter which requests and responses are recorded.
-   **Raw Logging**: Dumps the full, raw text of both the request and response to the console.

## Requirements

-   Python 3

## Usage

1.  **Run the proxy server:**

    You can run the proxy to record all HTTP traffic, or you can provide a hostname as a command-line argument to only record requests and responses for that specific host.

    *   To record all traffic:
        ```bash
        python3 recorder.py
        ```

    *   To record traffic for a specific host (e.g., `api.example.com`):
        ```bash
        python3 recorder.py api.example.com
        ```

    The proxy will start listening on `localhost:8080`.

2.  **Configure your client application to use the proxy:**

    You need to configure your client application (e.g., web browser, mobile app, `curl`) to send its HTTP traffic through the proxy server running at `http://localhost:8080`.

    How you do this depends on the client.

    **Example using `curl`:**

    To make a request through the proxy using `curl`, you can use the `-x` option:

    ```bash
    curl -x http://localhost:8080 http://api.example.com/some/endpoint
    ```

3.  **View the recorded data:**

    When your client sends a request to a matching host (or any host, if no filter is set), the full raw HTTP request and the server's raw HTTP response will be printed to the terminal where `recorder.py` is running.

    The output will look something like this:

    ```
    --- Request ---
    GET http://api.example.com/some/endpoint HTTP/1.1
    Host: api.example.com
    User-Agent: curl/7.81.0
    Accept: */*
    Proxy-Connection: Keep-Alive


    -----------------
    --- Response ---
    HTTP/1.1 200 OK
    Date: Tue, 21 Oct 2025 10:00:00 GMT
    Server: Apache
    Content-Length: 123
    Content-Type: application/json

    {"message": "Hello, world!"}
    ------------------
    ```

## Limitations

-   **HTTPS**: This proxy does **not** support HTTPS traffic. It can only be used for plain HTTP requests. Intercepting HTTPS would require a more complex Man-in-the-Middle (MITM) setup, which is beyond the scope of this simple tool.
