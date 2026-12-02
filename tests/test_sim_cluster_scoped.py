"""describe_resource finds cluster-scoped objects whatever namespace the call names."""

from sre_bench.fixtures import SimCluster, load_fixture


def _sim():
    return SimCluster(load_fixture("sre_pending_pod_capacity"))


def test_node_found_with_placeholder_namespace():
    out = _sim().call("describe_resource", kind="Node", name="worker-1", namespace="_")
    assert out.get("name") == "worker-1" and out.get("cpu_requested") == "7.5"


def test_node_found_with_the_pods_namespace():
    out = _sim().call("describe_resource", kind="Node", name="worker-1", namespace="staging")
    assert out.get("name") == "worker-1"


def test_namespaced_kinds_still_scoped():
    sim = _sim()
    pod = sim.state["pods"][0]
    assert "error" in sim.call("describe_resource", kind="Pod", name=pod["name"], namespace="elsewhere")
    found = sim.call("describe_resource", kind="Pod", name=pod["name"], namespace=pod["namespace"])
    assert found.get("name") == pod["name"]
