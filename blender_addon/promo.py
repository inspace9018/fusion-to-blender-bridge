"""
Paid-companion teaser panel (GitHub build only).

Left out of the extensions.blender.org package by build_extension.py: that
platform does not allow a Blender UI element to promote a commercial version
(ToS 6.1 / 6.3). ui.py registers the panel only if this module is present.
"""

# Fusion to Blender Lite
# Copyright (C) 2026 inspace
#
# This file is part of Fusion to Blender Lite.
#
# Fusion to Blender Lite is free software: you can redistribute it and/or modify it
# under the terms of the GNU General Public License as published by the Free
# Software Foundation, either version 3 of the License, or (at your option)
# any later version.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or
# FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for
# more details.
#
# You should have received a copy of the GNU General Public License along
# with this program. If not, see <https://www.gnu.org/licenses/>.

import bpy
from . import i18n
from .i18n import t

i18n._STRINGS.update({
    # ── Bridge Pro (the paid build of this same add-on) ───────────────────────
    # Lite drops four things into Pro (see LITE_SCOPE.md). Until now none of
    # them said so: the Mesh Quality dropdown simply had two fewer items and
    # the other three never appeared as a control at all, so a Lite user had
    # no way to learn the paid build does them. These strings are that notice.
    "pro_panel_lead":       {"ko": "Fusion 이 아는 것까지 함께 가져옵니다",
                             "en": "Brings across what Fusion knows too"},
    "pro_feat_colour":      {"ko": "Fusion Appearance 색 → Blender 머티리얼",
                             "en": "Fusion Appearance colours as materials"},
    "pro_feat_joints":      {"ko": "조인트가 컨트롤로 — 돌리면 자식 바디가 따라옴",
                             "en": "Joints as controls — rotate, child follows"},
    "pro_feat_edges":       {"ko": "Sharp · Seam 을 실제 CAD 면 경계에",
                             "en": "Sharp & Seam on real CAD face boundaries"},
    "pro_feat_fillet":      {"ko": "날카로운 CAD 모서리에 mm 단위 Auto Fillet",
                             "en": "Auto Fillet on sharp CAD edges, in mm"},
    "pro_feat_topo":        {"ko": "Ultra · Custom 메시 품질 · 면 약 25% 감소",
                             "en": "Ultra & Custom quality · ~25% fewer faces"},
    "pro_get_button":       {"ko": "Bridge Pro 보러 가기  →",
                             "en": "Get Bridge Pro  →"},
    "pro_quality_hint":     {"ko": "Ultra · Custom 은 Bridge Pro 에 있습니다",
                             "en": "Ultra & Custom are in Bridge Pro"},
    # ── ID Studio teaser (paid companion add-on) ─────────────────────────────
    "ids_teaser_audience":  {"ko": "제품 디자이너를 위한 렌더 스튜디오",
                             "en": "A render studio for product designers"},
    "ids_feat_cameras":     {"ko": "제품 카메라 세트 · 샷 프레이밍",
                             "en": "Product camera sets & shot framing"},
    "ids_feat_lights":      {"ko": "스튜디오 조명 + 섀도 캐처·백드롭",
                             "en": "Studio lights + shadow catcher & backdrop"},
    "ids_feat_cmf":         {"ko": "CMF 베리에이션 (컬러·소재·마감)",
                             "en": "CMF variants (colour · material · finish)"},
    "ids_feat_matrix":      {"ko": "Matrix 배치 렌더 — 컬렉션×카메라×CMF",
                             "en": "Matrix batch render — collection × camera × CMF"},
    "ids_get_button":       {"ko": "ID Studio 보러 가기  →",
                             "en": "Get ID Studio  →"},
    "ids_tagline":          {"ko": "싱크한 모델을 완성된 제품샷으로.",
                             "en": "From synced model to finished product shots."},
})

# ─── Bridge Pro (shipping today, so this one is on) ──────────────────────────
# Gumroad rather than Superhive: Gumroad hands the seller the buyer's email, so
# a sale here also starts the only customer list this project has. The tag is
# what tells a Gumroad view from this panel apart from one that came from the
# README or a marketplace listing.
BRIDGE_PRO_URL = ("https://nexuslabmain.gumroad.com/l/fusion-to-blender-bridge"
                  "?utm_source=lite_addon&utm_medium=panel&utm_campaign=bridge_pro")


def _bridge_pro_installed(scene=None) -> bool:
    """True when this file is running inside the paid build, or beside it.

    Two signals, because Pro can arrive either way. Vendored: Pro ships this
    package inside itself, and __init__ sets VENDORED at import. Side by side:
    Pro registers its own five-item quality property on the Scene, which is the
    same flag ui.py already uses to decide which dropdown to bind.

    `scene` is passed in by both callers, which have one from Blender already;
    bpy.context is only the fallback, since a panel's context is the reliable
    one and bpy.context can be in a different state during registration.
    """
    try:
        from . import VENDORED
        if VENDORED:
            return True
    except Exception:
        pass
    try:
        if scene is None:
            scene = bpy.context.scene
        return hasattr(scene, "bpro_mesh_quality")
    except Exception:
        return False


def draw_quality_hint(layout, scene) -> None:
    """One line under Mesh Quality naming where Ultra and Custom went.

    Called from ui.py through a try/except: this module is left out of the
    extensions-platform build, so on that platform the import fails and no
    commercial mention is drawn (ToS 6.1 / 6.3).
    """
    if _bridge_pro_installed(scene):
        return
    row = layout.column(align=True)
    row.scale_y = 0.7
    row.label(text=t("pro_quality_hint"), icon="INFO")


# ─── ID Studio upsell teaser (auto-hides once the paid add-on is installed) ───
# Hidden until ID Studio is actually for sale: flip PRO_TEASER_ENABLED to True
# at launch (and set PRO_BUY_URL to the real store page) to show it.
PRO_TEASER_ENABLED = False
PRO_BUY_URL = ""  # TODO: set to the real ID Studio store page before enabling the teaser


def _pro_installed() -> bool:
    """True if ID Studio for Blender is installed, so we don't nag buyers."""
    if hasattr(bpy.types, "FTB_PT_IDStudioTools"):
        return True
    try:
        for name in bpy.context.preferences.addons.keys():
            if "id_studio_for_blender" in name:
                return True
    except Exception:
        pass
    return False


class FTB_PT_ProPanel(bpy.types.Panel):
    bl_idname   = "FTB_PT_pro_panel"
    bl_label    = "ID Studio for Blender"
    bl_space_type  = "VIEW_3D"
    bl_region_type = "UI"
    bl_category    = "Fusion 360"
    bl_options     = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return PRO_TEASER_ENABLED and not _pro_installed()

    def draw(self, context):
        layout = self.layout
        box = layout.box()
        box.label(text=t("ids_teaser_audience"), icon="FUND")
        col = box.column(align=True)
        col.label(text=t("ids_feat_cameras"), icon="OUTLINER_OB_CAMERA")
        col.label(text=t("ids_feat_lights"), icon="LIGHT_AREA")
        col.label(text=t("ids_feat_cmf"), icon="MATERIAL")
        col.label(text=t("ids_feat_matrix"), icon="RENDER_ANIMATION")
        row = layout.row()
        row.scale_y = 1.3
        row.operator("wm.url_open", text=t("ids_get_button"),
                     icon="FUND").url = PRO_BUY_URL
        layout.label(text=t("ids_tagline"))


class FTB_PT_BridgeProPanel(bpy.types.Panel):
    """The four Lite-to-Pro differences, in the sidebar they are missing from.

    Closed by default and gone entirely once Pro is installed: the point is to
    be findable by someone who wondered where a feature went, not to be read
    again by someone who already paid.
    """
    bl_idname   = "FTB_PT_bridge_pro_panel"
    bl_label    = "Bridge Pro"
    bl_space_type  = "VIEW_3D"
    bl_region_type = "UI"
    bl_category    = "Fusion 360"
    bl_options     = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return not _bridge_pro_installed(getattr(context, "scene", None))

    def draw(self, context):
        layout = self.layout
        box = layout.box()
        box.label(text=t("pro_panel_lead"), icon="FUND")
        col = box.column(align=True)
        col.scale_y = 0.85
        col.label(text=t("pro_feat_colour"), icon="MATERIAL")
        col.label(text=t("pro_feat_joints"), icon="CONSTRAINT")
        col.label(text=t("pro_feat_edges"), icon="EDGESEL")
        col.label(text=t("pro_feat_fillet"), icon="MOD_BEVEL")
        col.label(text=t("pro_feat_topo"), icon="MESH_DATA")
        row = layout.row()
        row.scale_y = 1.3
        row.operator("wm.url_open", text=t("pro_get_button"),
                     icon="URL").url = BRIDGE_PRO_URL


PROMO_PANEL_CLASSES = [FTB_PT_BridgeProPanel, FTB_PT_ProPanel]
