from cheeku_infinity.workspaces.interface_smith import audit_html

def test_accessibility_audit_reports_common_issues():
    html = '<h1>Title</h1><h3>Skip</h3><img src="x"><input id="email"><div id="email"></div><a>Bad</a>'
    rules = {x["rule"] for x in audit_html(html)["issues"]}
    assert {"heading-order","image-alt","form-label","duplicate-id","link-purpose"} <= rules

def test_accessibility_audit_passes_labeled_markup():
    assert audit_html('<h1>Hi</h1><label for="n">Name</label><input id="n"><img alt="cat"><a href="/">Home</a>')["passed"]
