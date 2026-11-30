import json
from unittest.mock import patch
from urllib.parse import parse_qsl

import pytest
from anymail.exceptions import AnymailAPIError
from anymail.message import AnymailMessage
from django.core.mail import get_connection
from requests import Response

BACKEND = "apps.core.mail.backends.emaillabs.EmailBackend"


@pytest.fixture(autouse=True)
def emaillabs_settings(settings):
    settings.ANYMAIL = {
        "EMAILLABS_SMTP_ACCOUNT": "1.testu.smtp",
        "EMAILLABS_APP_KEY": "app-key",
        "EMAILLABS_SECRET_KEY": "secret-key",
    }


def api_response(data, status_code=200, message="Message sent"):
    response = Response()
    response.status_code = status_code
    response.encoding = "utf-8"
    response._content = json.dumps(
        {"status": "success", "message": message, "data": data}
    ).encode()
    return response


@pytest.fixture
def api():
    with patch("requests.Session.request") as request:
        request.return_value = api_response([{"to@eg.tld": "msg-id-1"}])
        yield request


def sent_data(api):
    return dict(parse_qsl(api.call_args.kwargs["data"], keep_blank_values=True))


def send(**kwargs):
    message = AnymailMessage(
        **{
            "subject": "Subject",
            "body": "Text body",
            "from_email": "Testu <from@eg.tld>",
            "to": ["to@eg.tld"],
            **kwargs,
        },
        connection=get_connection(BACKEND),
    )
    message.send()
    return message


def test_simple_message(api):
    message = send()
    assert api.call_args.kwargs["method"] == "POST"
    assert (
        api.call_args.kwargs["url"] == "https://api.emaillabs.net.pl/api/new_sendmail"
    )
    assert api.call_args.kwargs["auth"] == ("app-key", "secret-key")
    assert sent_data(api) == {
        "smtp_account": "1.testu.smtp",
        "subject": "Subject",
        "text": "Text body",
        "from": "from@eg.tld",
        "from_name": "Testu",
        "to[to@eg.tld]": "",
    }
    assert message.anymail_status.status == {"sent"}
    assert message.anymail_status.recipients["to@eg.tld"].message_id == "msg-id-1"


def test_full_message(api):
    message = AnymailMessage(
        subject="Subject",
        body="Text body",
        from_email="from@eg.tld",
        to=["to@eg.tld", "other@eg.tld"],
        reply_to=["reply@eg.tld"],
        tags=["tag"],
        connection=get_connection(BACKEND),
    )
    message.attach_alternative("<p>HTML</p>", "text/html")
    message.attach("file.txt", "content", "text/plain")
    message.merge_data = {"to@eg.tld": {"name": "To"}}
    message.merge_global_data = {"site": "Testu"}
    message.send()

    data = sent_data(api)
    assert data["html"] == "<p>HTML</p>"
    assert data["reply_to"] == "reply@eg.tld"
    assert data["tags[0]"] == "tag"
    assert data["to[to@eg.tld][vars][name]"] == "To"
    assert data["to[other@eg.tld]"] == ""
    assert data["global_vars[site]"] == "Testu"
    assert data["files[name]"] == "file.txt"
    assert data["files[mime]"] == "text/plain"


def test_template(api):
    send(body="", template_id="tpl-1")
    assert api.call_args.kwargs["url"].endswith("/sendmail_templates")
    assert sent_data(api)["template_id"] == "tpl-1"


def test_incorrect_address(api):
    api.return_value = api_response(
        [{"to@eg.tld": "h4sh@api > Address: A <to@eg.tld> is incorrect."}]
    )
    with pytest.raises(AnymailAPIError, match="is incorrect"):
        send()


def test_server_error(api):
    api.return_value = api_response([], status_code=500, message="Server down")
    with pytest.raises(AnymailAPIError, match="Server down"):
        send()


@pytest.mark.xfail(
    reason="set_extra_headers() updates self.data['headers'] which is never created",
    raises=KeyError,
    strict=True,
)
def test_extra_headers(api):
    send(headers={"X-Testu": "1"})


@pytest.mark.xfail(
    reason="set_recipients() uses self.all_recipients before EmaillabsPayload sets it",
    raises=AttributeError,
    strict=True,
)
def test_cc_and_bcc(api):
    send(cc=["cc1@eg.tld", "cc2@eg.tld"], bcc=["bcc@eg.tld"])
    data = sent_data(api)
    assert data["multi_cc"] == "1"
    assert data["cc[cc1@eg.tld]"] == data["cc[cc2@eg.tld]"] == ""
    assert data["bcc"] == "bcc@eg.tld"
