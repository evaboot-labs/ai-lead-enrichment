"""python3 -m unittest test_enrich"""
import unittest
from unittest import mock

import enrich

SITES = ["https://www.acme.com", "http://acme.com/about", "www.acme.com", "WWW.Acme.com/", "acme.com", " acme.com "]


class Website(unittest.TestCase):
    def test_an_email_on_the_company_site_is_not_held(self):
        for site in SITES:
            with self.subTest(site=site):
                self.assertEqual(enrich.email_held({"website": site}, {"email": "ana@acme.com"}), "")
                self.assertEqual(enrich.email_held({"website": ""}, {"email": "ana@acme.com", "company_domain": site}), "")

    def test_an_email_on_another_domain_is_still_held(self):
        for site in SITES:
            with self.subTest(site=site):
                self.assertTrue(enrich.email_held({"website": site}, {"email": "ana@other.com"}))
        self.assertTrue(enrich.email_held({"website": "wwwacme.com"}, {"email": "ana@acme.com"}))

    def test_the_email_finder_gets_the_bare_domain(self):
        for site in SITES:
            contact = {"firstname": "Ana", "lastname": "B", "company": "", "website": site}
            answer = (200, {"prospect": {"found_email": "ana@acme.com", "email_validity": "safe"}})
            with self.subTest(site=site), mock.patch.object(enrich, "call", return_value=answer) as call:
                found, error = enrich.finder(contact, "key")
                self.assertEqual(call.call_args.args[3]["company_domain"], "acme.com")
                self.assertEqual((found["company_domain"], error), ("acme.com", None))

    def test_no_company_and_no_site_is_not_sent(self):
        with mock.patch.object(enrich, "call") as call:
            found, error = enrich.finder({"firstname": "Ana", "lastname": "B", "company": "", "website": ""}, "key")
        self.assertIsNone(found)
        self.assertIn("company or domain", error)
        call.assert_not_called()


if __name__ == "__main__":
    unittest.main()
