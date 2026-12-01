"""Canonical schema contracts and strict validators for `ktb_karna_pipeline`."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import math
from pathlib import Path
from typing import Any, Literal

BeatSpeaker = Literal[
    "host_krish",
    "host_trish",
    "host_baltiboy",
    "karna",
    "drona",
    "duryodhana",
    "indra",
    "krishna",
]

VALID_SPEAKERS: tuple[str, ...] = (
    "host_krish",
    "host_trish",
    "host_baltiboy",
    "karna",
    "drona",
    "duryodhana",
    "indra",
    "krishna",
)
TRIO_SPEAKERS: frozenset[str] = frozenset({"host_krish", "host_trish", "host_baltiboy"})
STORY_SPEAKERS: frozenset[str] = frozenset({"karna", "drona", "duryodhana", "indra", "krishna"})

VALID_SCENE_IDS: tuple[str, ...] = (
    "trio_stage",
    "gurukul_rejection",
    "sabha_crown",
    "kavach_sacrifice",
    "kurukshetra_wheel",
)
VALID_POSES: tuple[str, ...] = (
    "idle",
    "talk",
    "point",
    "bow_aim",
    "shock",
    "kneel",
    "proud",
    "bless",
    "plead",
    "walk",
    "salute",
    "wheel_lift",
)
VALID_FACINGS: tuple[Any, ...] = ("left", "right", 1, -1)
VALID_MOUTHS: tuple[str, ...] = ("closed", "half", "open", "sad", "fierce")
VALID_BROWS: tuple[str, ...] = ("neutral", "raised", "furrowed", "sad")

TARGET_FPS: int = 30
TARGET_RESOLUTION: tuple[int, int] = (1080, 1920)
TARGET_DURATION_RANGE: tuple[float, float] = (45.0, 55.0)
TRAGIC_PAUSE_RANGE: tuple[float, float] = (0.5, 1.5)

FORBIDDEN_CAPTION_TOKENS: tuple[str, ...] = (
    "drawtext",
    "subtitles=",
    ".srt",
    ".ass",
    "captions_enabled=true",
    '"captions_enabled": true',
    '"captions_enabled":true',
    "burn_captions",
)

_REQUIRED_HOST_KEYS: tuple[str, ...] = (
    "character_id",
    "name",
    "species",
    "archetype",
    "prop",
    "voice_profile",
)


class SchemaValidationError(ValueError):
    """Raised when a pipeline contract or rubric invariant is violated."""


def _require_non_empty_str(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise SchemaValidationError(f"{field_name} must be a non-empty string")
    return value


def _require_int(value: Any, field_name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise SchemaValidationError(f"{field_name} must be an integer, got {type(value).__name__}")
    return value


def _require_finite_float(value: Any, field_name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise SchemaValidationError(f"{field_name} must be a number, got {type(value).__name__}")
    num = float(value)
    if not math.isfinite(num):
        raise SchemaValidationError(f"{field_name} must be finite, got {value!r}")
    return num


def _require_bool(value: Any, field_name: str) -> bool:
    if not isinstance(value, bool):
        raise SchemaValidationError(f"{field_name} must be a bool, got {type(value).__name__}")
    return value


def _check_no_forbidden_captions(text: str, field_name: str) -> None:
    lowered = text.lower()
    for token in FORBIDDEN_CAPTION_TOKENS:
        if token in lowered:
            raise SchemaValidationError(
                f"{field_name} contains forbidden caption directive token {token!r}"
            )


@dataclass
class CameraCue:
    """Measured KTB scroll/push-in camera directive (`BR-05`)."""

    pan_x0: float = 0.0
    pan_x1: float = 0.0
    zoom0: float = 1.0
    zoom1: float = 1.0

    def __post_init__(self) -> None:
        self.pan_x0 = _require_finite_float(self.pan_x0, "camera_cue.pan_x0")
        self.pan_x1 = _require_finite_float(self.pan_x1, "camera_cue.pan_x1")
        self.zoom0 = _require_finite_float(self.zoom0, "camera_cue.zoom0")
        self.zoom1 = _require_finite_float(self.zoom1, "camera_cue.zoom1")

    def validate(self) -> CameraCue:
        for attr in ("pan_x0", "pan_x1"):
            val = _require_finite_float(getattr(self, attr), f"camera_cue.{attr}")
            if not (-1.0 <= val <= 1.0):
                raise SchemaValidationError(
                    f"camera_cue.{attr} must be in [-1.0, 1.0], got {val}"
                )
        for attr in ("zoom0", "zoom1"):
            val = _require_finite_float(getattr(self, attr), f"camera_cue.{attr}")
            if not (0.5 <= val <= 3.0):
                raise SchemaValidationError(
                    f"camera_cue.{attr} must be in [0.5, 3.0], got {val}"
                )
        return self

    def to_dict(self) -> dict[str, float]:
        return {
            "pan_x0": float(self.pan_x0),
            "pan_x1": float(self.pan_x1),
            "zoom0": float(self.zoom0),
            "zoom1": float(self.zoom1),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CameraCue:
        if not isinstance(data, dict):
            raise SchemaValidationError("camera_cue must be a dict")
        required = ("pan_x0", "pan_x1", "zoom0", "zoom1")
        for key in required:
            if key not in data:
                raise SchemaValidationError(f"camera_cue missing required key {key!r}")
        cue = cls(
            pan_x0=data["pan_x0"],
            pan_x1=data["pan_x1"],
            zoom0=data["zoom0"],
            zoom1=data["zoom1"],
        )
        return cue.validate()


@dataclass
class PuppetAction:
    """Single character staging and rig instruction using normalized stage coords."""

    character: str
    pose: str
    facing: str | int
    x: float
    y: float
    scale: float
    action: str
    kavach_on: bool | None = None
    mouth: str | None = None
    brow: str | None = None

    def validate(self) -> PuppetAction:
        _require_non_empty_str(self.character, "puppet_action.character")
        if self.character not in VALID_SPEAKERS:
            raise SchemaValidationError(
                f"puppet_action.character {self.character!r} not in {VALID_SPEAKERS}"
            )
        _require_non_empty_str(self.pose, "puppet_action.pose")
        if self.pose not in VALID_POSES:
            raise SchemaValidationError(
                f"puppet_action.pose {self.pose!r} not in {VALID_POSES}"
            )
        if isinstance(self.facing, bool) or self.facing not in VALID_FACINGS:
            raise SchemaValidationError(
                f"puppet_action.facing {self.facing!r} must be one of {VALID_FACINGS}"
            )
        x_val = _require_finite_float(self.x, "puppet_action.x")
        y_val = _require_finite_float(self.y, "puppet_action.y")
        scale_val = _require_finite_float(self.scale, "puppet_action.scale")
        if not (0.0 <= x_val <= 1.0):
            raise SchemaValidationError(f"puppet_action.x must be in [0.0, 1.0], got {x_val}")
        if not (0.0 <= y_val <= 1.0):
            raise SchemaValidationError(f"puppet_action.y must be in [0.0, 1.0], got {y_val}")
        if not (0.25 <= scale_val <= 2.5):
            raise SchemaValidationError(
                f"puppet_action.scale must be in [0.25, 2.5], got {scale_val}"
            )
        _require_non_empty_str(self.action, "puppet_action.action")
        _check_no_forbidden_captions(self.action, "puppet_action.action")

        if self.kavach_on is not None:
            _require_bool(self.kavach_on, "puppet_action.kavach_on")
        if self.mouth is not None:
            if not isinstance(self.mouth, str) or self.mouth not in VALID_MOUTHS:
                raise SchemaValidationError(
                    f"puppet_action.mouth {self.mouth!r} not in {VALID_MOUTHS}"
                )
        if self.brow is not None:
            if not isinstance(self.brow, str) or self.brow not in VALID_BROWS:
                raise SchemaValidationError(
                    f"puppet_action.brow {self.brow!r} not in {VALID_BROWS}"
                )
        return self

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "character": self.character,
            "pose": self.pose,
            "facing": self.facing,
            "x": float(self.x),
            "y": float(self.y),
            "scale": float(self.scale),
            "action": self.action,
        }
        if self.kavach_on is not None:
            out["kavach_on"] = self.kavach_on
        if self.mouth is not None:
            out["mouth"] = self.mouth
        if self.brow is not None:
            out["brow"] = self.brow
        return out

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PuppetAction:
        if not isinstance(data, dict):
            raise SchemaValidationError("puppet_action must be a dict")
        required = ("character", "pose", "facing", "x", "y", "scale", "action")
        for key in required:
            if key not in data:
                raise SchemaValidationError(f"puppet_action missing required key {key!r}")
        act = cls(
            character=data["character"],
            pose=data["pose"],
            facing=data["facing"],
            x=data["x"],
            y=data["y"],
            scale=data["scale"],
            action=data["action"],
            kavach_on=data.get("kavach_on"),
            mouth=data.get("mouth"),
            brow=data.get("brow"),
        )
        return act.validate()


@dataclass
class SceneCue:
    """Scene-level visual and audio staging cue derived from a beat."""

    scene_id: str
    music_cue: str
    camera_cue: dict[str, float]
    puppet_actions: list[dict[str, Any]]
    trio_active: bool = False
    is_tragic_peak: bool = False
    duration_s: float = 0.0

    def validate(self) -> SceneCue:
        _require_non_empty_str(self.scene_id, "scene_cue.scene_id")
        if self.scene_id not in VALID_SCENE_IDS:
            raise SchemaValidationError(
                f"scene_cue.scene_id {self.scene_id!r} not in {VALID_SCENE_IDS}"
            )
        _require_non_empty_str(self.music_cue, "scene_cue.music_cue")
        _check_no_forbidden_captions(self.music_cue, "scene_cue.music_cue")
        CameraCue.from_dict(self.camera_cue).validate()
        if not isinstance(self.puppet_actions, list) or len(self.puppet_actions) < 1:
            raise SchemaValidationError("scene_cue.puppet_actions must be a non-empty list")
        for idx, action in enumerate(self.puppet_actions):
            try:
                parsed = PuppetAction.from_dict(action)
            except SchemaValidationError as exc:
                raise SchemaValidationError(f"scene_cue.puppet_actions[{idx}]: {exc}") from exc
            if self.is_tragic_peak and parsed.character in TRIO_SPEAKERS:
                raise SchemaValidationError(
                    f"BR-07 violation: trio character {parsed.character!r} present on tragic peak"
                )
        _require_bool(self.trio_active, "scene_cue.trio_active")
        _require_bool(self.is_tragic_peak, "scene_cue.is_tragic_peak")
        if self.is_tragic_peak and self.trio_active:
            raise SchemaValidationError(
                "BR-07 violation: trio_active must be False when is_tragic_peak is True"
            )
        dur = _require_finite_float(self.duration_s, "scene_cue.duration_s")
        if dur < 0.0:
            raise SchemaValidationError(f"scene_cue.duration_s must be >= 0.0, got {dur}")
        return self

    def to_dict(self) -> dict[str, Any]:
        return {
            "scene_id": self.scene_id,
            "music_cue": self.music_cue,
            "camera_cue": dict(self.camera_cue),
            "puppet_actions": [dict(p) for p in self.puppet_actions],
            "trio_active": self.trio_active,
            "is_tragic_peak": self.is_tragic_peak,
            "duration_s": float(self.duration_s),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SceneCue:
        if not isinstance(data, dict):
            raise SchemaValidationError("scene_cue must be a dict")
        required = ("scene_id", "music_cue", "camera_cue", "puppet_actions")
        for key in required:
            if key not in data:
                raise SchemaValidationError(f"scene_cue missing required key {key!r}")
        cue = cls(
            scene_id=data["scene_id"],
            music_cue=data["music_cue"],
            camera_cue=data["camera_cue"],
            puppet_actions=data["puppet_actions"],
            trio_active=data.get("trio_active", False),
            is_tragic_peak=data.get("is_tragic_peak", False),
            duration_s=data.get("duration_s", 0.0),
        )
        return cue.validate()


@dataclass
class EmotionalBeat:
    """Single narrative beat in the KTB-style story bible."""

    beat_id: str
    order: int
    scene_id: str
    speaker: str
    role: str
    emotion: str
    voice_direction: str
    hindi_text: str
    target_pause_s: float
    is_tragic_peak: bool
    trio_active: bool
    music_cue: str
    camera_cue: dict[str, float]
    puppet_actions: list[dict[str, Any]]

    def validate(self) -> EmotionalBeat:
        return validate_beat(self)

    def to_scene_cue(self, duration_s: float = 0.0) -> SceneCue:
        cue = SceneCue(
            scene_id=self.scene_id,
            music_cue=self.music_cue,
            camera_cue=dict(self.camera_cue),
            puppet_actions=[dict(p) for p in self.puppet_actions],
            trio_active=self.trio_active,
            is_tragic_peak=self.is_tragic_peak,
            duration_s=duration_s,
        )
        return cue.validate()

    def to_dict(self) -> dict[str, Any]:
        return {
            "beat_id": self.beat_id,
            "order": self.order,
            "scene_id": self.scene_id,
            "speaker": self.speaker,
            "role": self.role,
            "emotion": self.emotion,
            "voice_direction": self.voice_direction,
            "hindi_text": self.hindi_text,
            "target_pause_s": float(self.target_pause_s),
            "is_tragic_peak": self.is_tragic_peak,
            "trio_active": self.trio_active,
            "music_cue": self.music_cue,
            "camera_cue": dict(self.camera_cue),
            "puppet_actions": [dict(p) for p in self.puppet_actions],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EmotionalBeat:
        if not isinstance(data, dict):
            raise SchemaValidationError("beat must be a dict")
        required = (
            "beat_id",
            "order",
            "scene_id",
            "speaker",
            "role",
            "emotion",
            "voice_direction",
            "hindi_text",
            "target_pause_s",
            "is_tragic_peak",
            "trio_active",
            "music_cue",
            "camera_cue",
            "puppet_actions",
        )
        for key in required:
            if key not in data:
                raise SchemaValidationError(f"beat missing required key {key!r}")
        beat = cls(
            beat_id=data["beat_id"],
            order=data["order"],
            scene_id=data["scene_id"],
            speaker=data["speaker"],
            role=data["role"],
            emotion=data["emotion"],
            voice_direction=data["voice_direction"],
            hindi_text=data["hindi_text"],
            target_pause_s=data["target_pause_s"],
            is_tragic_peak=data["is_tragic_peak"],
            trio_active=data["trio_active"],
            music_cue=data["music_cue"],
            camera_cue=data["camera_cue"],
            puppet_actions=data["puppet_actions"],
        )
        return validate_beat(beat)


ScriptBeat = EmotionalBeat


@dataclass
class ScriptBible:
    """Top-level story bible and beat sheet (`work/script_beats.json`)."""

    title: str
    thesis: str
    target_duration_s: tuple[float, float] = TARGET_DURATION_RANGE
    fps: int = TARGET_FPS
    resolution: tuple[int, int] = TARGET_RESOLUTION
    captions_enabled: bool = False
    hosts: list[dict[str, Any]] = field(default_factory=list)
    beats: list[dict[str, Any]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not isinstance(self.target_duration_s, (tuple, list)) or len(self.target_duration_s) != 2:
            raise SchemaValidationError("target_duration_s must be a 2-element sequence")
        d0 = _require_finite_float(self.target_duration_s[0], "target_duration_s[0]")
        d1 = _require_finite_float(self.target_duration_s[1], "target_duration_s[1]")
        self.target_duration_s = (d0, d1)

        if not isinstance(self.resolution, (tuple, list)) or len(self.resolution) != 2:
            raise SchemaValidationError("resolution must be a 2-element sequence")
        w = _require_int(self.resolution[0], "resolution[0]")
        h = _require_int(self.resolution[1], "resolution[1]")
        self.resolution = (w, h)

        normalized_beats: list[dict[str, Any]] = []
        for beat in self.beats:
            if isinstance(beat, EmotionalBeat):
                normalized_beats.append(beat.to_dict())
            else:
                normalized_beats.append(beat)
        self.beats = normalized_beats

    def validate(self) -> ScriptBible:
        return validate_script_bible(self)

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "thesis": self.thesis,
            "target_duration_s": [float(self.target_duration_s[0]), float(self.target_duration_s[1])],
            "fps": self.fps,
            "resolution": [int(self.resolution[0]), int(self.resolution[1])],
            "captions_enabled": self.captions_enabled,
            "hosts": [dict(h) for h in self.hosts],
            "beats": [dict(b) for b in self.beats],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ScriptBible:
        if not isinstance(data, dict):
            raise SchemaValidationError("ScriptBible payload must be a dict")
        required = (
            "title",
            "thesis",
            "target_duration_s",
            "fps",
            "resolution",
            "captions_enabled",
            "hosts",
            "beats",
        )
        for key in required:
            if key not in data:
                raise SchemaValidationError(f"ScriptBible missing required key {key!r}")
        bible = cls(
            title=data["title"],
            thesis=data["thesis"],
            target_duration_s=data["target_duration_s"],
            fps=data["fps"],
            resolution=data["resolution"],
            captions_enabled=data["captions_enabled"],
            hosts=data["hosts"],
            beats=data["beats"],
        )
        return validate_script_bible(bible)


@dataclass
class TimelineEntry:
    """Single synthesized audio beat timing and lip-sync envelope (`work/timeline.json`)."""

    beat_id: str
    speaker: str
    wav_path: str
    start_s: float
    end_s: float
    duration_s: float
    pause_after_s: float
    env_30fps: list[float]
    accent_peaks_s: list[float]
    tts_engine: str

    def validate(self) -> TimelineEntry:
        return validate_timeline_entry(self)

    def to_dict(self) -> dict[str, Any]:
        return {
            "beat_id": self.beat_id,
            "speaker": self.speaker,
            "wav_path": self.wav_path,
            "start_s": float(self.start_s),
            "end_s": float(self.end_s),
            "duration_s": float(self.duration_s),
            "pause_after_s": float(self.pause_after_s),
            "env_30fps": [float(v) for v in self.env_30fps],
            "accent_peaks_s": [float(p) for p in self.accent_peaks_s],
            "tts_engine": self.tts_engine,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TimelineEntry:
        if not isinstance(data, dict):
            raise SchemaValidationError("TimelineEntry must be a dict")
        required = (
            "beat_id",
            "speaker",
            "wav_path",
            "start_s",
            "end_s",
            "duration_s",
            "pause_after_s",
            "env_30fps",
            "accent_peaks_s",
            "tts_engine",
        )
        for key in required:
            if key not in data:
                raise SchemaValidationError(f"TimelineEntry missing required key {key!r}")
        entry = cls(
            beat_id=data["beat_id"],
            speaker=data["speaker"],
            wav_path=data["wav_path"],
            start_s=data["start_s"],
            end_s=data["end_s"],
            duration_s=data["duration_s"],
            pause_after_s=data["pause_after_s"],
            env_30fps=data["env_30fps"],
            accent_peaks_s=data["accent_peaks_s"],
            tts_engine=data["tts_engine"],
        )
        return validate_timeline_entry(entry)


@dataclass
class TimelineManifest:
    """Master timeline manifest consumed by M3 folk audio and M4 scene director."""

    total_duration_s: float
    fps: int
    sample_rate: int
    entries: list[dict[str, Any]] = field(default_factory=list)

    def validate(self) -> TimelineManifest:
        return validate_timeline_manifest(self)

    def to_dict(self) -> dict[str, Any]:
        return {
            "total_duration_s": float(self.total_duration_s),
            "fps": self.fps,
            "sample_rate": self.sample_rate,
            "entries": [
                e.to_dict() if isinstance(e, TimelineEntry) else dict(e)
                for e in self.entries
            ],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TimelineManifest:
        if not isinstance(data, dict):
            raise SchemaValidationError("TimelineManifest must be a dict")
        required = ("total_duration_s", "fps", "sample_rate", "entries")
        for key in required:
            if key not in data:
                raise SchemaValidationError(f"TimelineManifest missing required key {key!r}")
        manifest = cls(
            total_duration_s=data["total_duration_s"],
            fps=data["fps"],
            sample_rate=data["sample_rate"],
            entries=data["entries"],
        )
        return validate_timeline_manifest(manifest)


@dataclass
class VerificationReport:
    """Automated QA verification report (`work/verification_report.json`)."""

    passed: bool
    mp4_path: str
    duration_s: float
    av_drift_s: float
    subtitle_streams: int
    integrated_lufs: float
    true_peak_db: float
    captions_detected: bool
    stepped_cadence_ok: bool
    checks: dict[str, dict[str, Any]] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)

    def validate(self) -> VerificationReport:
        return validate_verification_report(self)

    def to_dict(self) -> dict[str, Any]:
        return {
            "passed": self.passed,
            "mp4_path": self.mp4_path,
            "duration_s": float(self.duration_s),
            "av_drift_s": float(self.av_drift_s),
            "subtitle_streams": self.subtitle_streams,
            "integrated_lufs": float(self.integrated_lufs),
            "true_peak_db": float(self.true_peak_db),
            "captions_detected": self.captions_detected,
            "stepped_cadence_ok": self.stepped_cadence_ok,
            "checks": {k: dict(v) for k, v in self.checks.items()},
            "errors": list(self.errors),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> VerificationReport:
        if not isinstance(data, dict):
            raise SchemaValidationError("VerificationReport must be a dict")
        required = (
            "passed",
            "mp4_path",
            "duration_s",
            "av_drift_s",
            "subtitle_streams",
            "integrated_lufs",
            "true_peak_db",
            "captions_detected",
            "stepped_cadence_ok",
        )
        for key in required:
            if key not in data:
                raise SchemaValidationError(f"VerificationReport missing required key {key!r}")
        report = cls(
            passed=data["passed"],
            mp4_path=data["mp4_path"],
            duration_s=data["duration_s"],
            av_drift_s=data["av_drift_s"],
            subtitle_streams=data["subtitle_streams"],
            integrated_lufs=data["integrated_lufs"],
            true_peak_db=data["true_peak_db"],
            captions_detected=data["captions_detected"],
            stepped_cadence_ok=data["stepped_cadence_ok"],
            checks=data.get("checks", {}),
            errors=data.get("errors", []),
        )
        return validate_verification_report(report)


def validate_beat(beat: EmotionalBeat | dict[str, Any]) -> EmotionalBeat:
    """Validate a single `EmotionalBeat` against M1/M2/M3/M4 and BR-07 contracts."""
    if isinstance(beat, dict):
        return EmotionalBeat.from_dict(beat)
    if not isinstance(beat, EmotionalBeat):
        raise SchemaValidationError(f"Expected EmotionalBeat or dict, got {type(beat).__name__}")

    _require_non_empty_str(beat.beat_id, "beat.beat_id")
    order = _require_int(beat.order, "beat.order")
    if order < 1:
        raise SchemaValidationError(f"beat.order must be >= 1, got {order}")

    _require_non_empty_str(beat.scene_id, "beat.scene_id")
    if beat.scene_id not in VALID_SCENE_IDS:
        raise SchemaValidationError(
            f"beat.scene_id {beat.scene_id!r} not in {VALID_SCENE_IDS}"
        )

    _require_non_empty_str(beat.speaker, "beat.speaker")
    if beat.speaker not in VALID_SPEAKERS:
        raise SchemaValidationError(
            f"beat.speaker {beat.speaker!r} not in {VALID_SPEAKERS}"
        )

    _require_non_empty_str(beat.role, "beat.role")
    _require_non_empty_str(beat.emotion, "beat.emotion")
    _require_non_empty_str(beat.voice_direction, "beat.voice_direction")
    _require_non_empty_str(beat.hindi_text, "beat.hindi_text")
    _require_non_empty_str(beat.music_cue, "beat.music_cue")

    _check_no_forbidden_captions(beat.hindi_text, "beat.hindi_text")
    _check_no_forbidden_captions(beat.voice_direction, "beat.voice_direction")
    _check_no_forbidden_captions(beat.music_cue, "beat.music_cue")
    _check_no_forbidden_captions(beat.role, "beat.role")
    _check_no_forbidden_captions(beat.emotion, "beat.emotion")

    pause = _require_finite_float(beat.target_pause_s, "beat.target_pause_s")
    if not (0.0 <= pause <= 2.5):
        raise SchemaValidationError(
            f"beat.target_pause_s must be in [0.0, 2.5], got {pause}"
        )

    is_tragic = _require_bool(beat.is_tragic_peak, "beat.is_tragic_peak")
    trio_active = _require_bool(beat.trio_active, "beat.trio_active")

    CameraCue.from_dict(beat.camera_cue).validate()

    if not isinstance(beat.puppet_actions, list) or len(beat.puppet_actions) < 1:
        raise SchemaValidationError("beat.puppet_actions must be a non-empty list")

    parsed_actions: list[PuppetAction] = []
    for idx, raw_action in enumerate(beat.puppet_actions):
        try:
            parsed_actions.append(PuppetAction.from_dict(raw_action))
        except SchemaValidationError as exc:
            raise SchemaValidationError(
                f"beat {beat.beat_id!r} puppet_actions[{idx}]: {exc}"
            ) from exc

    # BR-07 Tone-Preserving Relief invariant
    if is_tragic:
        if trio_active:
            raise SchemaValidationError(
                f"BR-07 violation in beat {beat.beat_id!r}: "
                "trio_active must be False when is_tragic_peak is True"
            )
        if beat.speaker in TRIO_SPEAKERS:
            raise SchemaValidationError(
                f"BR-07 violation in beat {beat.beat_id!r}: "
                f"trio speaker {beat.speaker!r} cannot speak on tragic peak"
            )
        for act in parsed_actions:
            if act.character in TRIO_SPEAKERS:
                raise SchemaValidationError(
                    f"BR-07 violation in beat {beat.beat_id!r}: "
                    f"trio puppet {act.character!r} cannot appear on tragic peak"
                )

    return beat


def validate_script_bible(bible: ScriptBible | dict[str, Any]) -> ScriptBible:
    """Validate a complete `ScriptBible` against project and rubric invariants."""
    if isinstance(bible, dict):
        return ScriptBible.from_dict(bible)
    if not isinstance(bible, ScriptBible):
        raise SchemaValidationError(f"Expected ScriptBible or dict, got {type(bible).__name__}")

    _require_non_empty_str(bible.title, "ScriptBible.title")
    _require_non_empty_str(bible.thesis, "ScriptBible.thesis")
    _check_no_forbidden_captions(bible.title, "ScriptBible.title")
    _check_no_forbidden_captions(bible.thesis, "ScriptBible.thesis")

    captions = _require_bool(bible.captions_enabled, "ScriptBible.captions_enabled")
    if captions is not False:
        raise SchemaValidationError(
            "Zero-caption violation: ScriptBible.captions_enabled must strictly be False"
        )

    fps = _require_int(bible.fps, "ScriptBible.fps")
    if fps != TARGET_FPS:
        raise SchemaValidationError(f"ScriptBible.fps must be {TARGET_FPS}, got {fps}")

    if bible.resolution != TARGET_RESOLUTION:
        raise SchemaValidationError(
            f"ScriptBible.resolution must be {TARGET_RESOLUTION}, got {bible.resolution}"
        )

    if bible.target_duration_s != TARGET_DURATION_RANGE:
        raise SchemaValidationError(
            f"ScriptBible.target_duration_s must be {TARGET_DURATION_RANGE}, "
            f"got {bible.target_duration_s}"
        )

    if not isinstance(bible.hosts, list) or len(bible.hosts) < 3:
        raise SchemaValidationError("ScriptBible.hosts must define all 3 KTB Sutradhar hosts")

    seen_hosts: set[str] = set()
    for idx, host in enumerate(bible.hosts):
        if not isinstance(host, dict):
            raise SchemaValidationError(f"ScriptBible.hosts[{idx}] must be a dict")
        for key in _REQUIRED_HOST_KEYS:
            if key not in host:
                raise SchemaValidationError(
                    f"ScriptBible.hosts[{idx}] missing required key {key!r}"
                )
            if key == "voice_profile":
                if not isinstance(host[key], dict) or not host[key]:
                    raise SchemaValidationError(
                        f"ScriptBible.hosts[{idx}].voice_profile must be a non-empty dict"
                    )
            else:
                _require_non_empty_str(host[key], f"ScriptBible.hosts[{idx}].{key}")
        seen_hosts.add(host["character_id"])

    missing_hosts = TRIO_SPEAKERS - seen_hosts
    if missing_hosts:
        raise SchemaValidationError(
            f"ScriptBible.hosts missing required KTB hosts: {sorted(missing_hosts)}"
        )

    if not isinstance(bible.beats, list) or len(bible.beats) < 1:
        raise SchemaValidationError("ScriptBible.beats must be a non-empty list")

    validated_beats: list[EmotionalBeat] = []
    seen_ids: set[str] = set()
    for idx, raw_beat in enumerate(bible.beats):
        parsed = validate_beat(raw_beat)
        if parsed.order != idx + 1:
            raise SchemaValidationError(
                f"Beat {parsed.beat_id!r} has order={parsed.order}, expected {idx + 1}"
            )
        if parsed.beat_id in seen_ids:
            raise SchemaValidationError(f"Duplicate beat_id {parsed.beat_id!r}")
        seen_ids.add(parsed.beat_id)
        validated_beats.append(parsed)

    trio_beats = sum(1 for b in validated_beats if b.trio_active)
    if trio_beats < 2:
        raise SchemaValidationError(
            f"ScriptBible requires >= 2 trio_active beats (hook + outro), found {trio_beats}"
        )

    tragic_beats = sum(1 for b in validated_beats if b.is_tragic_peak)
    if tragic_beats < 2:
        raise SchemaValidationError(
            f"ScriptBible requires >= 2 is_tragic_peak beats, found {tragic_beats}"
        )

    silence_beats = sum(
        1
        for b in validated_beats
        if TRAGIC_PAUSE_RANGE[0] <= b.target_pause_s <= TRAGIC_PAUSE_RANGE[1]
    )
    if silence_beats < 2:
        raise SchemaValidationError(
            f"BR-10 requires >= 2 deliberate silence beats in {TRAGIC_PAUSE_RANGE}s, "
            f"found {silence_beats}"
        )

    return bible


def validate_timeline_entry(entry: TimelineEntry | dict[str, Any]) -> TimelineEntry:
    """Validate a single `TimelineEntry`."""
    if isinstance(entry, dict):
        return TimelineEntry.from_dict(entry)
    if not isinstance(entry, TimelineEntry):
        raise SchemaValidationError(
            f"Expected TimelineEntry or dict, got {type(entry).__name__}"
        )

    _require_non_empty_str(entry.beat_id, "TimelineEntry.beat_id")
    _require_non_empty_str(entry.speaker, "TimelineEntry.speaker")
    if entry.speaker not in VALID_SPEAKERS:
        raise SchemaValidationError(
            f"TimelineEntry.speaker {entry.speaker!r} not in {VALID_SPEAKERS}"
        )
    _require_non_empty_str(entry.wav_path, "TimelineEntry.wav_path")
    _require_non_empty_str(entry.tts_engine, "TimelineEntry.tts_engine")

    start_s = _require_finite_float(entry.start_s, "TimelineEntry.start_s")
    end_s = _require_finite_float(entry.end_s, "TimelineEntry.end_s")
    duration_s = _require_finite_float(entry.duration_s, "TimelineEntry.duration_s")
    pause_after_s = _require_finite_float(entry.pause_after_s, "TimelineEntry.pause_after_s")

    if start_s < 0.0:
        raise SchemaValidationError(f"TimelineEntry.start_s must be >= 0.0, got {start_s}")
    if end_s < start_s:
        raise SchemaValidationError(
            f"TimelineEntry.end_s ({end_s}) must be >= start_s ({start_s})"
        )
    if duration_s < 0.0:
        raise SchemaValidationError(
            f"TimelineEntry.duration_s must be >= 0.0, got {duration_s}"
        )
    if pause_after_s < 0.0:
        raise SchemaValidationError(
            f"TimelineEntry.pause_after_s must be >= 0.0, got {pause_after_s}"
        )

    if not isinstance(entry.env_30fps, list) or len(entry.env_30fps) < 1:
        raise SchemaValidationError("TimelineEntry.env_30fps must be a non-empty list")
    for idx, val in enumerate(entry.env_30fps):
        num = _require_finite_float(val, f"TimelineEntry.env_30fps[{idx}]")
        if not (0.0 <= num <= 1.0):
            raise SchemaValidationError(
                f"TimelineEntry.env_30fps[{idx}] must be in [0.0, 1.0], got {num}"
            )

    if not isinstance(entry.accent_peaks_s, list):
        raise SchemaValidationError("TimelineEntry.accent_peaks_s must be a list")
    for idx, peak in enumerate(entry.accent_peaks_s):
        p = _require_finite_float(peak, f"TimelineEntry.accent_peaks_s[{idx}]")
        if p < 0.0:
            raise SchemaValidationError(
                f"TimelineEntry.accent_peaks_s[{idx}] must be >= 0.0, got {p}"
            )

    return entry


def validate_timeline_manifest(manifest: TimelineManifest | dict[str, Any]) -> TimelineManifest:
    """Validate a complete `TimelineManifest`."""
    if isinstance(manifest, dict):
        return TimelineManifest.from_dict(manifest)
    if not isinstance(manifest, TimelineManifest):
        raise SchemaValidationError(
            f"Expected TimelineManifest or dict, got {type(manifest).__name__}"
        )

    total_dur = _require_finite_float(manifest.total_duration_s, "TimelineManifest.total_duration_s")
    if total_dur <= 0.0:
        raise SchemaValidationError(
            f"TimelineManifest.total_duration_s must be > 0.0, got {total_dur}"
        )
    fps = _require_int(manifest.fps, "TimelineManifest.fps")
    if fps != TARGET_FPS:
        raise SchemaValidationError(f"TimelineManifest.fps must be {TARGET_FPS}, got {fps}")
    sample_rate = _require_int(manifest.sample_rate, "TimelineManifest.sample_rate")
    if sample_rate < 16000:
        raise SchemaValidationError(
            f"TimelineManifest.sample_rate must be >= 16000, got {sample_rate}"
        )
    if not isinstance(manifest.entries, list) or len(manifest.entries) < 1:
        raise SchemaValidationError("TimelineManifest.entries must be a non-empty list")

    prev_end = 0.0
    for idx, raw_entry in enumerate(manifest.entries):
        parsed = validate_timeline_entry(raw_entry)
        if parsed.start_s < prev_end - 1e-6:
            raise SchemaValidationError(
                f"TimelineManifest.entries[{idx}] start_s={parsed.start_s} overlaps "
                f"previous end_s={prev_end}"
            )
        prev_end = parsed.end_s

    if total_dur < prev_end - 1e-6:
        raise SchemaValidationError(
            f"TimelineManifest.total_duration_s ({total_dur}) < last end_s ({prev_end})"
        )

    return manifest


def validate_verification_report(
    report: VerificationReport | dict[str, Any],
) -> VerificationReport:
    """Validate a `VerificationReport` and enforce consistency."""
    if isinstance(report, dict):
        return VerificationReport.from_dict(report)
    if not isinstance(report, VerificationReport):
        raise SchemaValidationError(
            f"Expected VerificationReport or dict, got {type(report).__name__}"
        )

    passed = _require_bool(report.passed, "VerificationReport.passed")
    _require_non_empty_str(report.mp4_path, "VerificationReport.mp4_path")
    dur = _require_finite_float(report.duration_s, "VerificationReport.duration_s")
    if dur < 0.0:
        raise SchemaValidationError(f"VerificationReport.duration_s must be >= 0.0, got {dur}")
    drift = _require_finite_float(report.av_drift_s, "VerificationReport.av_drift_s")
    if drift < 0.0:
        raise SchemaValidationError(f"VerificationReport.av_drift_s must be >= 0.0, got {drift}")
    sub_streams = _require_int(report.subtitle_streams, "VerificationReport.subtitle_streams")
    if sub_streams < 0:
        raise SchemaValidationError(
            f"VerificationReport.subtitle_streams must be >= 0, got {sub_streams}"
        )
    _require_finite_float(report.integrated_lufs, "VerificationReport.integrated_lufs")
    _require_finite_float(report.true_peak_db, "VerificationReport.true_peak_db")
    captions_detected = _require_bool(
        report.captions_detected, "VerificationReport.captions_detected"
    )
    stepped_ok = _require_bool(
        report.stepped_cadence_ok, "VerificationReport.stepped_cadence_ok"
    )

    if not isinstance(report.checks, dict):
        raise SchemaValidationError("VerificationReport.checks must be a dict")
    if not isinstance(report.errors, list):
        raise SchemaValidationError("VerificationReport.errors must be a list")

    if passed:
        if captions_detected:
            raise SchemaValidationError(
                "VerificationReport.passed cannot be True when captions_detected is True"
            )
        if sub_streams != 0:
            raise SchemaValidationError(
                "VerificationReport.passed cannot be True when subtitle_streams > 0"
            )
        if not stepped_ok:
            raise SchemaValidationError(
                "VerificationReport.passed cannot be True when stepped_cadence_ok is False"
            )
        if len(report.errors) > 0:
            raise SchemaValidationError(
                "VerificationReport.passed cannot be True when errors is non-empty"
            )

    return report


def save_script_bible(bible: ScriptBible, path: str | Path) -> Path:
    """Validate and save a `ScriptBible` to UTF-8 JSON."""
    validated = validate_script_bible(bible)
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(validated.to_dict(), indent=2, ensure_ascii=False)
    out_path.write_text(payload + "\n", encoding="utf-8")
    return out_path


def load_script_bible(path: str | Path) -> ScriptBible:
    """Load and validate a `ScriptBible` from UTF-8 JSON."""
    in_path = Path(path)
    if not in_path.exists():
        raise FileNotFoundError(f"ScriptBible JSON not found: {in_path}")
    raw = json.loads(in_path.read_text(encoding="utf-8"))
    return ScriptBible.from_dict(raw)
