from prometheus_client import start_http_server
import config

def run_metrics():
    start_http_server(config.PROMETHEUS_PORT)

if __name__ == "__main__":
    run_metrics()
