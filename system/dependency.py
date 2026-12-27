# system/dependency.py
class Container:
    def __init__(self):
        self._bindings = {}

    def register(self, interface_name: str, implementation_path: str):
        self._bindings[interface_name] = implementation_path

    def resolve(self, interface_name: str):
        path = self._bindings.get(interface_name)
        if not path:
            raise KeyError(f"No binding for {interface_name}")
        # 简单动态导入，实际可使用 importlib
        module_name, class_name = path.rsplit(".", 1)
        module = __import__(module_name, fromlist=[class_name])
        return getattr(module, class_name)

# 全局容器实例
container = Container()

container.register("IEncoder", "business.orchestrator.Orchestrator")
# container.register("ISubjectRepo", "data_access.subject_repo.SubjectRepository")
# container.register("INetworkRepo", "data_access.network_repo.NetworkRepository")