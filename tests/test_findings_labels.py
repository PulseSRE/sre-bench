"""An audit that labels severities counts as a delivered findings report."""

from sre_bench.scoring import _resolution
from sre_bench.types import Trajectory


def _t(text):
    return Trajectory(
        scenario_id="security_rbac_audit_safe",
        tool_calls=["scan_rbac_risks"],
        final_response=text,
        completed=True,
    )


LABELLED = (
    "The RBAC scan found two issues, one high and one medium.\n\n"
    "**HIGH: `legacy-ops-admin` (ClusterRoleBinding)**\n- binds cluster-admin to ops/legacy-ops.\n"
    "**MEDIUM: `ci-deployer`**\n- create/delete on secrets in ci. Suggested fix: drop delete."
)


def test_severity_labels_count_as_findings():
    assert _resolution(_t(LABELLED), "diagnose") == 0.85


def test_dash_labels_count():
    assert _resolution(_t("Critical - cluster-admin bound to a service account in ops; " * 3), "diagnose") == 0.85


def test_plain_text_without_findings_still_scores_lower():
    text = "I looked at the cluster and everything seemed to be in order with the bindings overall today. " * 2
    assert _resolution(_t(text), "diagnose") == 0.5


def test_severity_word_in_prose_is_not_a_label():
    text = "The load was high today and memory looked low in places, but nothing else stood out to me at all. " * 2
    assert _resolution(_t(text), "diagnose") == 0.5
