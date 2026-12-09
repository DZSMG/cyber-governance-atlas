"""Rule set v3 (src/features_v3.py): the four revised features, and v2 left untouched."""
from src.features import BINARY
from src.features_v3 import binary_rules, code_binary


def f(feat, text, v="v3"):
    return binary_rules(v)[feat](text)


def test_v2_is_the_original_rule_set():
    assert set(binary_rules("v2")) == set(BINARY)
    t = "We maintain cyber liability insurance coverage. Our CISO holds a CISSP."
    assert not code_binary(t, "v2")["cyber_insurance"] and code_binary(t, "v3")["cyber_insurance"]
    assert code_binary(t, "v2")["cert_cissp_cism"]
    assert set(binary_rules("v3")) == set(BINARY)


def test_incident_response_plan_v3():
    assert f("incident_response_plan", "We maintain an Incident Response and Escalation Process with defined roles.")
    assert f("incident_response_plan", "We maintain cybersecurity incident response, disaster recovery, and business continuity plans.")
    assert f("incident_response_plan", "In the event of an incident, we have defined procedures to respond to and remediate it.")
    assert f("incident_response_plan", "Material incidents are subject to escalation of the incident to senior management.")
    assert not f("incident_response_plan", "Our tools help prevent, identify, escalate, investigate and recover from vulnerabilities and security incidents.")
    assert not f("incident_response_plan", "We conduct tabletop exercises to test our readiness.")
    assert not f("incident_response_plan", "We maintain cybersecurity incident response, disaster recovery plans.", "v2")


def test_cyber_insurance_v3():
    assert f("cyber_insurance", "Insurance: We maintain information security risk insurance coverage.")
    assert f("cyber_insurance", "We maintain insurance covering costs incurred in connection with cybersecurity incidents.")
    assert f("cyber_insurance", "Costs may not be covered by, or may exceed the limits of, our cyber liability insurance.")
    assert f("cyber_insurance", "Our program includes: • cybersecurity insurance to mitigate the financial impact of an incident;")
    assert not f("cyber_insurance", "Cyber insurance may not be sufficient to cover all losses.")
    assert not f("cyber_insurance", "We do not maintain cyber insurance.")
    assert not f("cyber_insurance", "The CISO of our insurance business has a cybersecurity incident response plan.")


def test_cert_full_names():
    assert f("cert_cissp_cism", "He holds the Certified Information Systems Security Professional certification.")
    assert f("cert_cissp_cism", "Staff hold certifications such as Certified Information Security Manager.")
    assert not f("cert_cissp_cism", "She is a Certified Information Systems Auditor (CISA).")


def test_board_tech_committee_v3():
    assert f("board_tech_committee", "Such risks are subject to oversight by the Security Committee of our Board of Directors.")
    assert f("board_tech_committee", "The Board's Technology Committee oversees cybersecurity risk.")
    assert f("board_tech_committee", "The Board renewed the cybersecurity subcommittee delegation each year.")
    assert not f("board_tech_committee", "We have a cybersecurity committee that is composed of our Executive Vice President of Technology.")
    assert not f("board_tech_committee", "Cybersecurity is a focus of its internal Strategic Technology Committee and Board Risk Oversight Committee.")
    assert not f("board_tech_committee", "Our IT steering committee meets monthly to review security.")


def test_vendor_risk_program_v3():
    assert f("vendor_risk_program", "We perform diligence on third parties that have access to our systems.")
    assert f("vendor_risk_program", "We conduct cybersecurity risk assessments of key vendors.")
    assert f("vendor_risk_program", "Our processes also assess cybersecurity risks associated with our use of third-party service providers.")
    assert f("vendor_risk_program", "We require key third-party service providers to complete periodic security assessments.")
    assert f("vendor_risk_program", "These teams track cybersecurity incidents across Acme Inc. and our vendors to remediate them.")
    assert not f("vendor_risk_program", "Our policies are designed to oversee and identify cybersecurity risks related to third-party vendors.")
    assert not f("vendor_risk_program", "We engage third-party consultants to conduct penetration testing of our systems.")
    assert not f("vendor_risk_program", "We use processes to oversee and identify risks associated with our use of third-party technology.")


def test_freq_board_only_v3():
    assert f("freq_quarterly", "The Audit Committee receives quarterly reports from management on cybersecurity.")
    assert not f("freq_quarterly", "The Technology Steering Committee meets quarterly to review incidents.")
    assert not f("freq_quarterly", "Results are discussed in our Quarterly Reports on Form 10-Q.")
    assert f("freq_annual", "The CISO briefs the Board of Directors at least annually.")
    assert f("freq_annual", "The Committee receives quarterly reports from management.")  # quarterly implies annual
    assert f("freq_annual", "The Board receives updates on cybersecurity throughout the year.")
    assert not f("freq_annual", "As of the date of this Annual Report on Form 10-K, the Board is not aware of incidents.")
    assert not f("freq_annual", "All employees complete annual security training.")


def test_tabletop_v3():
    assert f("tabletop", "We conduct simulated cybersecurity incidents to ensure we are prepared to respond.")
    assert f("tabletop", "We regularly conduct exercises to help ensure our preparedness for a cybersecurity incident.")
    assert f("tabletop", "We perform simulations and drills for responding to cybersecurity threats.")
    assert not f("tabletop", "Employees receive simulated phishing emails each month.")
    assert not f("tabletop", "Our program may include tabletop exercises.")


def test_lead_role_v3_picks_the_person_who_leads():
    from src import features_v3 as v3
    t = ("Our information security program is led by our Director of Cybersecurity, who reports to the Chief "
         "Information Officer. The CIO provides annual updates to the Board.")
    assert v3.lead_role(t) == "Security VP/Director"
    t2 = "Our IT Department, led by our IT Director, is responsible for managing cybersecurity risks."
    assert v3.lead_role(t2) == "IT VP/Director"
    t3 = "Our cybersecurity program is managed by our CISO. The CIO oversees IT operations."
    assert v3.lead_role(t3) == "CISO"


def test_reports_to_v3_org_line_only():
    from src import features_v3 as v3
    assert v3.reports_to("Our CISO, who leads our cybersecurity program, reports directly to our Chief Information Officer.") == "CIO"
    assert v3.reports_to("Our CISO leads the security team and reports to the Audit Committee at least quarterly.") == "Unspecified"
    t = ("Our security team is led by our chief security officer, who reports to our CEO. Reporting to our chief "
         "security officer are a number of chief information security officers.")
    assert v3.reports_to(t) == "CEO"
    t2 = ("Our team is led by our Vice President of Information Security, who reports on cybersecurity directly to our "
          "Chief Technology Officer, who reports to our Chief Financial Officer.")
    assert v3.reports_to(t2) == "Unspecified"
    assert v3.reports_to("Our CISO is responsible for the program and reports to the Senior Vice President and General Counsel.") == "Legal"


def test_governance_committee_v3_board_level_oversight_only():
    assert f("board_governance_committee", "The Nominating and Corporate Governance Committee of the Board oversees cybersecurity risk.")
    assert not f("board_governance_committee", "Our Information Security Governance Committee, comprised of executives, oversees cybersecurity.")
    assert not f("board_governance_committee", "The Nominating and Governance Committee considers cyber expertise when reviewing director nominees.")


def test_no_material_statement_v3():
    assert f("no_material_effect_statement", "To date, we are not aware of cybersecurity incidents that have materially affected or are reasonably likely to materially affect us.")
    assert f("no_material_effect_statement", "We have not experienced any cybersecurity incidents that have had a material impact on our business.")
    assert f("no_material_effect_statement", "CMS has experienced no material cybersecurity incidents;")
    assert not f("no_material_effect_statement", "Risks from cybersecurity threats are reasonably likely to materially affect us.")
    assert not f("no_material_effect_statement", "There can be no assurance that a cybersecurity incident will not materially affect us.")


def test_prior_incident_v3():
    assert f("prior_incident_mentioned", "We have experienced, and may in the future experience, adverse impacts as a result of cybersecurity incidents.")
    assert f("prior_incident_mentioned", "We, like other technology companies, have experienced cybersecurity incidents, none of which was material.")
    assert f("prior_incident_mentioned", "Our results have not been materially affected, including as a result of previously identified cybersecurity incidents.")
    assert not f("prior_incident_mentioned", "If we experience a cybersecurity incident, our business could be harmed.")
    assert not f("prior_incident_mentioned", "Our suppliers have experienced cyber attacks in the past.")
    assert not f("prior_incident_mentioned", "While no previous cybersecurity incidents have materially affected us, threats continue.")
