"""Async image origins, transformed URLs, jobs, presets, and usage."""

from typing import Dict, Optional, cast
from urllib.parse import quote

from .async_client import _AsyncHttp
from .images import (
    ImageJob,
    ImageJobList,
    ImageOrigin,
    ImageOriginConfig,
    ImageOriginKind,
    ImageOriginList,
    ImageOriginValidation,
    ImagePreset,
    ImagePresetList,
    ImageS3Credentials,
    ImageSource,
    ImageTransformSpec,
    ImageURL,
    ImageUsage,
    ImageVisibility,
    _list_params,
    _path_id,
    _required_idempotency_key,
)


class AsyncImages:
    """Operations available as ``async_portabyte.images``."""

    def __init__(self, http: _AsyncHttp) -> None:
        self._http = http

    async def list_origins(
        self, *, cursor: Optional[str] = None, limit: Optional[int] = None
    ) -> ImageOriginList:
        response = await self._http.api(
            "GET", "image-origins", params=_list_params(cursor, limit)
        )
        return cast(ImageOriginList, response)

    async def create_origin(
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
        response = await self._http.api("POST", "image-origins", body=body)
        return cast(ImageOrigin, response)

    async def get_origin(self, origin_id: str) -> ImageOrigin:
        response = await self._http.api("GET", _path_id("image-origins", origin_id))
        return cast(ImageOrigin, response)

    async def update_origin(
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
        response = await self._http.api(
            "PATCH", _path_id("image-origins", origin_id), body=body
        )
        return cast(ImageOrigin, response)

    async def delete_origin(self, origin_id: str) -> None:
        await self._http.api("DELETE", _path_id("image-origins", origin_id))

    async def validate_origin(self, origin_id: str) -> ImageOriginValidation:
        response = await self._http.api(
            "POST", _path_id("image-origins", origin_id) + "/validate"
        )
        return cast(ImageOriginValidation, response)

    async def invalidate_origin(
        self, origin_id: str, *, path: Optional[str] = None
    ) -> None:
        body = {} if path is None else {"path": path}
        await self._http.api(
            "POST",
            _path_id("image-origins", origin_id) + "/invalidate",
            body=body,
        )

    async def list_jobs(
        self, *, cursor: Optional[str] = None, limit: Optional[int] = None
    ) -> ImageJobList:
        response = await self._http.api(
            "GET", "image-jobs", params=_list_params(cursor, limit)
        )
        return cast(ImageJobList, response)

    async def create_job(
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
        response = await self._http.api(
            "POST",
            "image-jobs",
            body={"source": source, "transform": transform},
            headers=headers,
        )
        return cast(ImageJob, response)

    async def get_job(self, job_id: str) -> ImageJob:
        response = await self._http.api("GET", _path_id("image-jobs", job_id))
        return cast(ImageJob, response)

    async def cancel_job(self, job_id: str) -> ImageJob:
        response = await self._http.api(
            "POST", _path_id("image-jobs", job_id) + "/cancel"
        )
        return cast(ImageJob, response)

    async def retry_job(self, job_id: str, idempotency_key: str) -> ImageJob:
        key = _required_idempotency_key(idempotency_key)
        response = await self._http.api(
            "POST",
            _path_id("image-jobs", job_id) + "/retry",
            headers={"Idempotency-Key": key},
        )
        return cast(ImageJob, response)

    async def list_presets(
        self, *, cursor: Optional[str] = None, limit: Optional[int] = None
    ) -> ImagePresetList:
        response = await self._http.api(
            "GET", "image-presets", params=_list_params(cursor, limit)
        )
        return cast(ImagePresetList, response)

    async def create_preset(
        self, name: str, spec: ImageTransformSpec
    ) -> ImagePreset:
        response = await self._http.api(
            "POST", "image-presets", body={"name": name, "spec": spec}
        )
        return cast(ImagePreset, response)

    async def get_preset(self, name: str, version: int) -> ImagePreset:
        if isinstance(version, bool) or not isinstance(version, int) or version < 1:
            raise ValueError("Preset version must be a positive integer.")
        path = "image-presets/" + quote(name, safe="") + "/" + str(version)
        response = await self._http.api("GET", path)
        return cast(ImagePreset, response)

    async def usage(self, from_date: str, to_date: str) -> ImageUsage:
        if not from_date or not to_date:
            raise ValueError("Both inclusive UTC usage dates are required.")
        response = await self._http.api(
            "GET",
            "image-usage",
            params={"from": from_date, "to": to_date},
        )
        return cast(ImageUsage, response)

    async def image_url(
        self, source: ImageSource, transform: ImageTransformSpec
    ) -> ImageURL:
        """Create a short-lived transformed delivery URL for an asset or origin."""
        response = await self._http.api(
            "POST",
            "image-urls",
            body={"source": source, "transform": transform},
        )
        return cast(ImageURL, response)
