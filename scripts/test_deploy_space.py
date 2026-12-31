"""No credentials, network calls, or Hub writes. Exercise the real publication gates."""
from hashlib import sha1
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace as Obj
from unittest import TestCase, main
from unittest.mock import Mock, patch

import deploy_space as app


def tree(payload):
    return [Obj(path=k, blob_id=sha1(b"blob %d\0" % len(v) + v, usedforsecurity=False).hexdigest())
            for k, v in payload.items()]


class DeploymentTests(TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)
        for name in app.FILES:
            (self.folder / name).write_text(name)
        (self.folder / "README.md").write_text("---\nsdk: static\napp_file: index.html\n---\n")
        (self.folder / "index.html").write_text("engine.js scene.js app.js style.css")
        self.files = app.snapshot(self.folder)
        self.info = Obj(id=app.TARGET, sdk="static", sha="1" * 40, private=True, runtime=Obj(stage="RUNNING"))
        self.api = Mock()
        self.api.whoami.return_value = {"name": app.TARGET.split("/")[0]}
        self.api.space_info.return_value = self.info
        self.api.list_repo_commits.return_value = [Obj(title="initial commit")]
        self.api.list_repo_tree.return_value = tree({"README.md": b"starter"})
        quiet = patch.object(app, "summary")
        self.addCleanup(quiet.stop)
        quiet.start()

    def publish(self):
        app.publish(self.api, Obj, self.files, "f" * 40)

    def test_space_card_description_length(self):
        card = self.folder / "README.md"
        text = card.read_text().replace("sdk: static", "sdk: static\nshort_description: " + "x" * 60)
        card.write_text(text)
        self.assertEqual(app.snapshot(self.folder)["README.md"], text.encode())
        card.write_text(text.replace("x" * 60, "x" * 61))
        with self.assertRaisesRegex(ValueError, "short_description"):
            app.snapshot(self.folder)

    def test_rejects_extra_and_linked_files(self):
        extra = self.folder / "sample.csv"
        extra.touch()
        with self.assertRaises(ValueError):
            app.snapshot(self.folder)
        extra.unlink()
        (self.folder / "style.css").unlink()
        (self.folder / "style.css").symlink_to(self.folder / "LICENSE")
        with self.assertRaises(ValueError):
            app.snapshot(self.folder)

    def test_rejects_wrong_account_or_sdk(self):
        self.api.whoami.return_value = {"name": "other"}
        with self.assertRaises(ValueError):
            self.publish()
        self.api.whoami.return_value = {"name": app.TARGET.split("/")[0]}
        self.info.sdk = "gradio"
        with self.assertRaises(ValueError):
            self.publish()
        self.api.create_commit.assert_not_called()

    def test_preserves_foreign_files_and_edits(self):
        self.api.list_repo_tree.return_value = tree({"other.txt": b"preserve"})
        with self.assertRaises(ValueError):
            self.publish()
        self.api.list_repo_tree.return_value = tree({"README.md": b"edited"})
        self.api.list_repo_commits.return_value = [Obj(title="edit the Space")]
        with self.assertRaises(ValueError):
            self.publish()
        self.api.create_commit.assert_not_called()

    def test_conditional_upload_and_unchanged_rerun(self):
        self.api.create_commit.return_value = Obj(oid="2" * 40)
        self.api.space_info.side_effect = [self.info, Obj(**{**vars(self.info), "sha": "2" * 40})]
        self.api.list_repo_tree.side_effect = [tree({"README.md": b"starter"}), tree(self.files)]
        self.publish()
        args = self.api.create_commit.call_args.kwargs
        self.assertEqual((args["repo_id"], args["repo_type"], args["parent_commit"]),
                         (app.TARGET, "space", self.info.sha))
        self.assertEqual({op.path_in_repo: op.path_or_fileobj for op in args["operations"]}, self.files)
        self.api.space_info.side_effect = None
        self.api.list_repo_tree.side_effect = None
        self.api.list_repo_tree.return_value = tree(self.files)
        self.publish()
        self.api.create_commit.assert_called_once()

    def test_public_static_host_and_browser_gate(self):
        self.info.private = False
        self.api.list_repo_tree.return_value = tree(self.files)
        output = self.folder / "outputs"
        urls = []

        def read(url, timeout):
            prefix = "https://zlysunshine-ethosgpt.static.hf.space/"
            self.assertTrue(url.startswith(prefix))
            name = url[len(prefix):].split("?")[0]
            urls.append(name)
            body = self.files[name]
            if name == "index.html":
                body = b"<!-- platform header -->" + body
            stream = BytesIO(body)
            stream.geturl = lambda: url
            return stream

        with patch.dict(app.os.environ, {"GITHUB_OUTPUT": str(output)}), patch.object(app, "urlopen", read):
            self.publish()
            self.assertEqual(output.read_text(), "public_verified=true\n")
            self.assertEqual(urls, ["index.html", "engine.js", "app.js", "scene.js", "style.css"])
            self.assertFalse(app.public_smoke(dict(self.files, **{"engine.js": b"stale"}), self.info.sha))
            output.unlink()
            self.info.private = True
            self.publish()
            self.assertFalse(output.exists())

    def test_detects_a_bad_upload(self):
        self.api.create_commit.return_value = Obj(oid="2" * 40)
        with self.assertRaisesRegex(ValueError, "hashes differ"):
            self.publish()


if __name__ == "__main__":
    main()
