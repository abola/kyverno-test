from kubernetes import client, config

_api_client = None

def get_api_client() -> client.ApiClient:
    global _api_client
    if _api_client is None:
        try:
            config.load_incluster_config()
        except config.ConfigException:
            config.load_kube_config()
        _api_client = client.ApiClient()
    return _api_client

def get_apps_v1() -> client.AppsV1Api:
    return client.AppsV1Api(get_api_client())

def get_core_v1() -> client.CoreV1Api:
    return client.CoreV1Api(get_api_client())

def get_custom_objects() -> client.CustomObjectsApi:
    return client.CustomObjectsApi(get_api_client())
