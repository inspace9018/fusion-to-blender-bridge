# Privacy Policy — Fusion to Blender Bridge

**The bridge does not send analytics or model data to a developer-operated server.** Live sync is local. Optional STEP installation and links you click can make external requests, as described below.

This policy covers Fusion to Blender Bridge in all its forms: the Fusion 360
add-in, the Blender add-on (free and paid builds), and the installer that sets
them up. Fusion's own account and connectivity requirements are separate.

## 1. What data the app collects

The bridge contains no analytics, automatic crash reporting, usage tracking,
separate account system or licence-server check. It processes model data and
stores settings and diagnostic logs locally. We do not receive those files
automatically. You may choose to send a diagnostic log when requesting support.

## 2. How data is handled and used

- The Fusion add-in reads the open design document when Blender requests a sync:
  geometry, component structure, transforms, visibility, appearance properties
  and joint definitions. The bridge does not modify the Fusion design.
- Live-sync data travels over a local socket at `127.0.0.1:9080` to Blender on
  the same computer. This sync does not upload model data to an external server.
- After you choose Install STEP Support and confirm, Blender's Python runs pip
  to download `cadquery-ocp` and its dependencies into the Python user directory.
  It uses the configured package index, normally PyPI. Download and installation
  sizes depend on platform and version. TLS certificate verification remains
  enabled, including when retrying with the system certificate store.
- After installation, STEP files are processed locally. The package installation
  command does not upload your design documents.
- Documentation, privacy and Pro links open external websites in your browser
  when you click them.
- Settings and diagnostic logs remain on your computer. See section 4 for their
  contents and retention.

## 3. Third parties

We operate no server that receives the bridge's model data or usage analytics.

When you confirm STEP installation, the configured package index and download
hosts receive your IP address and ordinary package-request information.
The default is PyPI (`pypi.org` and `files.pythonhosted.org`); custom pip
configuration may use a different index or proxy. Those providers' own privacy
policies govern their request logs. PyPI's policy is available at
<https://policies.python.org/pypi.org/Privacy-Notice/>.

When you click a documentation, privacy or Pro link, the destination website
receives a normal browser request under its own privacy policy. These requests
are distinct from local model sync.

You can use live sync without installing STEP support or opening these links.
The core installer copies the bundled add-on files locally; optional STEP
dependency installation is a separate network operation.

## 4. Retention — what is kept, where, and for how long

The bridge does not automatically send us the files listed below. They stay on
your own machine until you delete them. External providers may retain request
logs under their own policies, as described in section 3.

| What | Where (Windows) | Kept for |
|---|---|---|
| Blender add-on settings (language, auto-connect) | Blender's own preferences: `%APPDATA%\Blender Foundation\Blender\<version>\config\userpref.blend` | Until you change or remove them |
| Per-scene options (quality, toggles) | Inside the `.blend` file you save | As long as you keep that file |
| Fusion add-in files | `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\fusion_to_blender_addon_fusion\` | Until uninstalled |
| Add-in settings (the log size limit) | `%LOCALAPPDATA%\FusionToBlenderBridge\settings.json` | Until you change or delete it |
| **Diagnostic log** | `%LOCALAPPDATA%\FusionToBlenderBridge\fusion_bridge_log.txt` | **Bounded.** It rotates at a size you choose — 2 MB by default, set in Fusion under Settings — keeping one previous file, so it never occupies more than twice that |
| STEP support packages, if you installed them | Your Python user directory, e.g. `%APPDATA%\Python\Python311\site-packages` | Until you uninstall them |

**About the diagnostic log.** It records what the add-in did during a sync:
body and component names, appearance names, counts, and errors. Those names
come from your design, so treat the file as you would the design itself. It is
written only to your own disk and is never transmitted anywhere. It exists so
that when a sync goes wrong you have evidence instead of a guess. You can
delete it at any time — the add-in simply starts a new one — and you can send
it to us voluntarily when reporting a problem, which is the only circumstance
in which we would ever see it.

Its size is yours to decide: **Fusion ▸ Fusion to Blender ▸ Settings ▸ Log size
limit**. Past that size the file rotates and one previous copy is kept, so it
cannot grow without end. **Fusion ▸ Fusion to Blender ▸ Open Log Folder** takes
you straight to it.

## 5. Deleting your data, and withdrawing consent

The bridge has no analytics collection to opt out of. Optional STEP downloads
require your confirmation, and external links open only when clicked.

The one action that asks for your consent is the STEP-support install. It does
nothing until you press its button and confirm. To undo it, uninstall the downloaded
packages with `pip uninstall cadquery-ocp vtk` — the rest of the software is
unaffected.

**To remove everything this software has put on your machine:**

1. Run the installer again and choose Uninstall (or remove the add-on from
   Blender's Preferences, and the add-in folder from Fusion's AddIns folder).
2. Delete the folder `%LOCALAPPDATA%\FusionToBlenderBridge\`, which holds the
   diagnostic log and the add-in's own settings file. Nothing else of yours is
   in there.
3. Delete the STEP packages, if you installed them (step above).

If you used a version before 2026-08-27, the log lived at
`%USERPROFILE%\Documents\fusion_bridge_log.txt`. Newer versions no longer write
there — a diagnostic file does not belong in your documents — but they do not
reach into that folder to tidy up either, so delete that old file yourself if
it is still around.

Blender's own preference file and your `.blend` files belong to Blender and to
you; removing the add-on leaves them intact.

**Requests.** You may still write to <inspace9018@gmail.com> to ask what we
hold about you, or to ask for deletion. We do not automatically receive bridge usage or model data. If you have sent
us support correspondence or diagnostic files, identify that correspondence
so we can review your request. We will respond **within 30 days**.

## Verifiability

The complete source code is published under GPL-3.0-or-later at
<https://github.com/inspace9018/fusion-to-blender-bridge>, so every claim
above can be checked by reading the code.

## Contact

Questions about this policy: <inspace9018@gmail.com>

Publisher: Nexus Lab
Last updated: 2026-11-12
