"""Image origins, transformed URLs, jobs, presets, and usage."""

from typing import Dict, List, Literal, Optional, TypedDict, Union, cast
from urllib.parse import quote

from .client import _Http


ImageOriginKind = Literal["s3", "https"]
ImageVisibility = Literal["public", "private"]
ImageFormat = Literal["source", "jpg", "png", "webp", "avif"]
ImageFit = Literal["cover", "contain", "inside", "outside", "fill"]


class ImageS3Config(TypedDict):
    endpoint: str
    bucket: str
    region: str
    forcePathStyle: bool


class ImageHTTPSConfig(TypedDict):
    host: str


class S3OriginConfig(TypedDict):
    s3: ImageS3Config


class HTTPSOriginConfig(TypedDict):
    https: ImageHTTPSConfig


ImageOriginConfig = Union[S3OriginConfig, HTTPSOriginConfig]


class ImageS3Credentials(TypedDict):
    accessKeyId: str
    secretAccessKey: str


class ImageCrop(TypedDict):
    x: int
    y: int
    width: int
    height: int


class ImageTransformSpec(TypedDict, total=False):
    width: int
    height: int
    fit: ImageFit
    crop: ImageCrop
    aspect: str
    focal_x: float
    focal_y: float
    dpr: Literal[1, 2, 3]
    format: ImageFormat
    quality: int
    rotate: Literal[0, 90, 180, 270]
    flip: Literal["horizontal", "vertical"]
    metadata: Literal["strip", "preserve"]
    preserve_icc: bool
    page: int
    compression_effort: int
    progressive: bool
    preset: str


class _CanonicalImageTransformOptional(TypedDict, total=False):
    width: int
    height: int
    crop: ImageCrop
    aspect: str
    focal_x: float
    focal_y: float
    flip: Literal["horizontal", "vertical"]
    page: int
    compression_effort: int


class CanonicalImageTransformSpec(_CanonicalImageTransformOptional):
    fit: ImageFit
    dpr: Literal[1, 2, 3]
    format: ImageFormat
    quality: int
    rotate: Literal[0, 90, 180, 270]
    metadata: Literal["strip", "preserve"]
    preserve_icc: bool
    progressive: bool


class ImageSourceAsset(TypedDict):
    kind: Literal["asset"]
    assetId: str


class ImageSourceOrigin(TypedDict):
    kind: Literal["origin"]
    originId: str
    path: str


ImageSource = Union[ImageSourceAsset, ImageSourceOrigin]


class ImageOrigin(TypedDict):
    id: str
    projectId: str
    kind: ImageOriginKind
    config: ImageOriginConfig
    credentialStatus: Literal["none", "configured"]
    pathPrefix: str
    visibility: ImageVisibility
    freshnessSeconds: int
    generation: int
    createdAt: str
    updatedAt: str


class _ImageOriginCreateOptional(TypedDict, total=False):
    pathPrefix: str
    freshnessSeconds: int
    credentials: ImageS3Credentials


class ImageOriginCreateRequest(_ImageOriginCreateOptional):
    kind: ImageOriginKind
    config: ImageOriginConfig
    visibility: ImageVisibility


class ImageOriginUpdateRequest(TypedDict, total=False):
    config: ImageOriginConfig
    pathPrefix: str
    visibility: ImageVisibility
    freshnessSeconds: int
    credentials: ImageS3Credentials


class ImageJobCreateRequest(TypedDict):
    source: ImageSource
    transform: ImageTransformSpec


class ImagePresetCreateRequest(TypedDict):
    name: str
    spec: ImageTransformSpec


class ImageOriginList(TypedDict):
    records: List[ImageOrigin]
    cursor: str


class _ImageJobOptional(TypedDict, total=False):
    result: "ImageDerivative"
    deliveryUrl: str
    error: "ImageJobError"
    startedAt: str
    completedAt: str


class ImageJobError(TypedDict):
    code: str
    message: str
    retryable: bool


class _ImageMetadataOptional(TypedDict, total=False):
    dominant_color: str
    blur_placeholder: str


class ImageMetadata(_ImageMetadataOptional):
    contentType: str
    sizeBytes: int
    width: int
    height: int
    format: Literal["jpg", "png", "webp", "avif"]


class ImageDerivative(TypedDict):
    id: str
    projectId: str
    source: ImageSource
    sourceRevision: str
    transform: CanonicalImageTransformSpec
    transformDigest: str
    processorVersion: str
    metadata: ImageMetadata
    createdAt: str


class ImageJob(_ImageJobOptional):
    id: str
    projectId: str
    source: ImageSource
    sourceRevision: str
    transform: CanonicalImageTransformSpec
    transformDigest: str
    processorVersion: str
    state: Literal["queued", "processing", "completed", "failed", "cancelled"]
    attempts: int
    retryCount: int
    cancelRequested: bool
    createdAt: str
    updatedAt: str


class ImageJobList(TypedDict):
    records: List[ImageJob]
    cursor: str


class _ImageOriginValidationOptional(TypedDict, total=False):
    error: ImageJobError


class ImageOriginValidation(_ImageOriginValidationOptional):
    valid: bool
    checkedAt: str


class ImagePreset(TypedDict):
    id: str
    projectId: str
    name: str
    version: int
    spec: CanonicalImageTransformSpec
    createdAt: str


class ImagePresetList(TypedDict):
    records: List[ImagePreset]
    cursor: str


class DailyImageUsage(TypedDict):
    date: str
    sourceReads: int
    sourceBytesRead: int
    processingUnits: int
    derivativeStorageBytes: int
    derivativeDeliveryBytes: int


class ImageUsage(TypedDict):
    records: List[DailyImageUsage]


class ImageURL(TypedDict):
    url: str
    expiresAt: str


class ImageListOptions(TypedDict, total=False):
    cursor: str
    limit: int


def _required_idempotency_key(value: str) -> str:
    if (
        not isinstance(value, str)
        or not 1 <= len(value) <= 255
        or "\r" in value
        or "\n" in value
    ):
        raise ValueError("Idempotency key must contain 1 to 255 characters.")
    return value


def _path_id(resource: str, value: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f"A {resource.rstrip('s')} ID is required.")
    return resource + "/" + quote(value, safe="")


def _list_params(cursor: Optional[str], limit: Optional[int]) -> Dict[str, object]:
    params: Dict[str, object] = {}
    if cursor is not None:
        params["cursor"] = cursor
    if limit is not None:
        params["limit"] = limit
    return params


class Images:
    """Operations available as ``portabyte.images``."""

    def __init__(self, http: _Http) -> None:
        self._http = http

    def list_origins(
        self, *, cursor: Optional[str] = None, limit: Optional[int] = None
    ) -> ImageOriginList:
        response = self._http.api(
            "GET", "image-origins", params=_list_params(cursor, limit)
        )
        return cast(ImageOriginList, response)

    def create_origin(
        self,
        kind: ImageOriginKind,
        config: ImageOriginConfig,
        visibility: ImageVisibility,
        *,
        path_prefix: Optional[str] = None,
        freshness_seconds: Optional[int] = None,
        credentials: Optional[ImageS3Credentials] = None,
    ) -> ImageOrigin:
        body: Dict[str, object] = {
            "kind": kind,
            "config": config,
            "visibility": visibility,
        }
        for key, value in (
            ("pathPrefix", path_prefix),
            ("freshnessSeconds", freshness_seconds),
            ("credentials", credentials),
        ):
            if value is not None:
                body[key] = value
        response = self._http.api("POST", "image-origins", body=body)
        return cast(ImageOrigin, response)

    def get_origin(self, origin_id: str) -> ImageOrigin:
        response = self._http.api("GET", _path_id("image-origins", origin_id))
        return cast(ImageOrigin, response)

    def update_origin(
        self,
        origin_id: str,
        *,
        config: Optional[ImageOriginConfig] = None,
        path_prefix: Optional[str] = None,
        visibility: Optional[ImageVisibility] = None,
        freshness_seconds: Optional[int] = None,
        credentials: Optional[ImageS3Credentials] = None,
    ) -> ImageOrigin:
        body: Dict[str, object] = {}
        for key, value in (
            ("config", config),
            ("pathPrefix", path_prefix),
            ("visibility", visibility),
            ("freshnessSeconds", freshness_seconds),
            ("credentials", credentials),
        ):
            if value is not None:
                body[key] = value
        path = _path_id("image-origins", origin_id)
        response = self._http.api("PATCH", path, body=body)
        return cast(ImageOrigin, response)

    def delete_origin(self, origin_id: str) -> None:
        self._http.api("DELETE", _path_id("image-origins", origin_id))

    def validate_origin(self, origin_id: str) -> ImageOriginValidation:
        path = _path_id("image-origins", origin_id) + "/validate"
        return cast(ImageOriginValidation, self._http.api("POST", path))

    def invalidate_origin(self, origin_id: str, *, path: Optional[str] = None) -> None:
        body = {} if path is None else {"path": path}
        self._http.api(
            "POST",
            _path_id("image-origins", origin_id) + "/invalidate",
            body=body,
        )

    def list_jobs(
        self, *, cursor: Optional[str] = None, limit: Optional[int] = None
    ) -> ImageJobList:
        response = self._http.api(
            "GET", "image-jobs", params=_list_params(cursor, limit)
        )
        return cast(ImageJobList, response)

    def create_job(
        self,
        source: ImageSource,
        transform: ImageTransformSpec,
        *,
        idempotency_key: Optional[str] = None,
    ) -> ImageJob:
        key = (
            _required_idempotency_key(idempotency_key)
            if idempotency_key is not None
            else None
        )
        headers = {} if key is None else {"Idempotency-Key": key}
        return cast(
            ImageJob,
            self._http.api(
                "POST",
                "image-jobs",
                body={"source": source, "transform": transform},
                headers=headers,
            ),
        )

    def get_job(self, job_id: str) -> ImageJob:
        response = self._http.api("GET", _path_id("image-jobs", job_id))
        return cast(ImageJob, response)

    def cancel_job(self, job_id: str) -> ImageJob:
        response = self._http.api(
            "POST", _path_id("image-jobs", job_id) + "/cancel"
        )
        return cast(ImageJob, response)

    def retry_job(self, job_id: str, idempotency_key: str) -> ImageJob:
        key = _required_idempotency_key(idempotency_key)
        return cast(
            ImageJob,
            self._http.api(
                "POST",
                _path_id("image-jobs", job_id) + "/retry",
                headers={"Idempotency-Key": key},
            ),
        )

    def list_presets(
        self, *, cursor: Optional[str] = None, limit: Optional[int] = None
    ) -> ImagePresetList:
        response = self._http.api(
            "GET", "image-presets", params=_list_params(cursor, limit)
        )
        return cast(ImagePresetList, response)

    def create_preset(self, name: str, spec: ImageTransformSpec) -> ImagePreset:
        return cast(
            ImagePreset,
            self._http.api(
                "POST", "image-presets", body={"name": name, "spec": spec}
            ),
        )

    def get_preset(self, name: str, version: int) -> ImagePreset:
        if isinstance(version, bool) or not isinstance(version, int) or version < 1:
            raise ValueError("Preset version must be a positive integer.")
        path = "image-presets/" + quote(name, safe="") + "/" + str(version)
        response = self._http.api("GET", path)
        return cast(ImagePreset, response)

    def usage(self, from_date: str, to_date: str) -> ImageUsage:
        if not from_date or not to_date:
            raise ValueError("Both inclusive UTC usage dates are required.")
        return cast(
            ImageUsage,
            self._http.api(
                "GET", "image-usage", params={"from": from_date, "to": to_date}
            ),
        )

    def image_url(
        self, source: ImageSource, transform: ImageTransformSpec
    ) -> ImageURL:
        """Create a short-lived transformed delivery URL for an asset or origin."""
        return cast(
            ImageURL,
            self._http.api(
                "POST",
                "image-urls",
                body={"source": source, "transform": transform},
            ),
        )
