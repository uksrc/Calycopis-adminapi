# <meta:header>
#   <meta:licence>
#     Copyright (C) 2026 University of Manchester.
#
#     This information is free software: you can redistribute it and/or modify
#     it under the terms of the GNU General Public License as published by
#     the Free Software Foundation, either version 3 of the License, or
#     (at your option) any later version.
#
#     This information is distributed in the hope that it will be useful,
#     but WITHOUT ANY WARRANTY; without even the implied warranty of
#     MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#     GNU General Public License for more details.
#
#     You should have received a copy of the GNU General Public License
#     along with this program.  If not, see <http://www.gnu.org/licenses/>.
#   </meta:licence>
# </meta:header>
#
# AIMetrics: [
#     {
#     "interval": "2026-12-23T16:36:53/2026-12-23T16:50:00",
#     "name": "@deepseek-ai/dsh",
#     "version": "0.2.2-rc.5",
#     "model": "deepseek-v4.1-flash-1017",
#     "contribution": {
#       "value": 100,
#       "units": "%"
#       }
#     },
#     {
#     "interval": "2026-12-23T18:39:13/2026-12-23T18:42:55",
#     "name": "@deepseek-ai/dsh",
#     "version": "0.2.2-rc.5",
#     "model": "deepseek-v4.1-flash-1017",
#     "contribution": {
#       "value": 1,
#       "units": "%"
#       }
#     },
#     {
#     "interval": "2026-12-27T06:06:54/2026-12-27T06:10:50",
#     "name": "@deepseek-ai/dsh",
#     "version": "0.2.2-rc.5",
#     "model": "deepseek-flash",
#     "contribution": {
#       "value": 29,
#       "units": "%"
#       }
#     }
#   ]
#

import os
from pathlib import Path
import unittest

import yaml
from openapi_spec_validator import validate


SCHEMA_FILE = Path("/tmp") / os.environ.get(
    "CALYCOPIS_ADMINAPI_SCHEMA_FILE",
    "calycopis-adminapi-1.0.0.yaml",
)

EXPECTED_OPERATIONS = {
    "/admin/identities": {"post"},
    "/admin/pools/compute": {"get", "post"},
    "/admin/pools/compute/{uuid}": {"get", "post"},
    "/admin/pools/compute/{poolUuid}/allocations": {"get", "post"},
    "/admin/allocations/compute/{uuid}": {"get", "post", "delete"},
    "/admin/pools/compute/{poolUuid}/policies": {"get", "post"},
    "/admin/policies/compute/{uuid}": {"get", "post", "delete"},
    "/admin/pools/storage": {"get", "post"},
    "/admin/pools/storage/{uuid}": {"get", "post"},
    "/admin/pools/storage/{poolUuid}/allocations": {"get", "post"},
    "/admin/allocations/storage/{uuid}": {"get", "post", "delete"},
    "/admin/pools/storage/{poolUuid}/policies": {"get", "post"},
    "/admin/policies/storage/{uuid}": {"get", "post", "delete"},
}

UPDATE_PATHS = {
    "/admin/pools/compute/{uuid}",
    "/admin/pools/storage/{uuid}",
    "/admin/allocations/compute/{uuid}",
    "/admin/allocations/storage/{uuid}",
    "/admin/policies/compute/{uuid}",
    "/admin/policies/storage/{uuid}",
}


class SchemaTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        with SCHEMA_FILE.open(encoding="utf-8") as stream:
            cls.spec = yaml.safe_load(stream)

    def test_schema_is_valid_openapi_3_1(self):
        validate(self.spec)
        self.assertEqual("3.1.0", self.spec["openapi"])

    def test_exact_operation_inventory(self):
        actual = {
            path: {
                method
                for method in item
                if method in {"get", "post", "put", "patch", "delete"}
            }
            for path, item in self.spec["paths"].items()
        }
        self.assertEqual(EXPECTED_OPERATIONS, actual)
        self.assertEqual(13, len(actual))
        self.assertEqual(29, sum(len(methods) for methods in actual.values()))

    def test_operation_ids_are_unique(self):
        operation_ids = [
            operation["operationId"]
            for item in self.spec["paths"].values()
            for method, operation in item.items()
            if method in {"get", "post", "put", "patch", "delete"}
        ]
        self.assertEqual(len(operation_ids), len(set(operation_ids)))

    def test_problem_details_allow_extension_members(self):
        problem = self.spec["components"]["schemas"]["AdminProblemDetails"]
        self.assertIs(True, problem.get("additionalProperties"))

    def test_success_responses_are_json_and_yaml(self):
        for path, item in self.spec["paths"].items():
            for method, operation in item.items():
                if method not in {"get", "post", "put", "patch", "delete"}:
                    continue
                for status, response in operation["responses"].items():
                    if not str(status).startswith("2"):
                        continue
                    if status == "204":
                        self.assertNotIn("content", response, f"{method} {path} {status}")
                        continue
                    self.assertIn("content", response, f"{method} {path} {status}")
                    media_types = set(response["content"])
                    self.assertEqual(
                        {"application/json", "application/yaml"},
                        media_types,
                        f"{method} {path} {status}",
                    )

    def test_error_responses_are_problem_json(self):
        for path, item in self.spec["paths"].items():
            for method, operation in item.items():
                if method not in {"get", "post", "put", "patch", "delete"}:
                    continue
                for status, response in operation["responses"].items():
                    status_text = str(status)
                    is_error = status_text == "default" or status_text[:1] in {"4", "5"}
                    if is_error:
                        self.assertIn("content", response, f"{method} {path} {status}")
                        self.assertEqual(
                            {"application/problem+json"},
                            set(response["content"]),
                            f"{method} {path} {status}",
                        )

    def test_request_bodies_are_json_and_yaml(self):
        for path, item in self.spec["paths"].items():
            for method, operation in item.items():
                if method not in {"get", "post", "put", "patch", "delete"}:
                    continue
                request_body = operation.get("requestBody")
                if request_body is not None:
                    self.assertEqual(
                        {"application/json", "application/yaml"},
                        set(request_body["content"]),
                        f"{method} {path}",
                    )

    def test_update_requests_use_the_shared_kind_discriminator(self):
        for path in UPDATE_PATHS:
            operation = self.spec["paths"][path]["post"]
            for media_type, media in operation["requestBody"]["content"].items():
                self.assertEqual(
                    "#/components/schemas/AdminUpdate",
                    media["schema"]["$ref"],
                    f"{path} {media_type}",
                )

    def test_update_discriminator_covers_every_update_schema(self):
        update = self.spec["components"]["schemas"]["AdminUpdate"]
        mapping = update["discriminator"]["mapping"]
        self.assertEqual("kind", update["discriminator"]["propertyName"])
        expected_kinds = {
            "uri:compute-pool-update": "AdminComputePoolUpdate",
            "uri:storage-pool-update": "AdminStoragePoolUpdate",
            "uri:compute-allocation-update": "AdminComputeAllocationUpdate",
            "uri:storage-allocation-update": "AdminStorageAllocationUpdate",
            "uri:compute-memory-floor-policy-update": "AdminComputeMemoryFloorPolicyUpdate",
            "uri:compute-memory-ceiling-policy-update": "AdminComputeMemoryCeilingPolicyUpdate",
            "uri:compute-owner-policy-update": "AdminComputeOwnerPolicyUpdate",
            "uri:compute-time-window-policy-update": "AdminComputeTimeWindowPolicyUpdate",
            "uri:storage-size-floor-policy-update": "AdminStorageSizeFloorPolicyUpdate",
            "uri:storage-size-ceiling-policy-update": "AdminStorageSizeCeilingPolicyUpdate",
            "uri:storage-owner-policy-update": "AdminStorageOwnerPolicyUpdate",
            "uri:storage-time-window-policy-update": "AdminStorageTimeWindowPolicyUpdate",
        }
        self.assertEqual(
            set(expected_kinds),
            set(mapping),
        )
        for kind, name in expected_kinds.items():
            self.assertEqual("#/components/schemas/" + name, mapping[kind])

    def test_policy_discriminator_mappings(self):
        schemas = self.spec["components"]["schemas"]

        def mapped(name):
            return "#/components/schemas/" + name
        self.assertEqual(
            {
                "memory-floor": mapped("AdminComputeMemoryFloorPolicy"),
                "memory-ceiling": mapped("AdminComputeMemoryCeilingPolicy"),
                "owner": mapped("AdminComputeOwnerPolicy"),
                "time-window": mapped("AdminComputeTimeWindowPolicy"),
            },
            schemas["AdminComputePolicy"]["discriminator"]["mapping"],
        )
        self.assertEqual(
            {
                "size-floor": mapped("AdminStorageSizeFloorPolicy"),
                "size-ceiling": mapped("AdminStorageSizeCeilingPolicy"),
                "owner": mapped("AdminStorageOwnerPolicy"),
                "time-window": mapped("AdminStorageTimeWindowPolicy"),
            },
            schemas["AdminStoragePolicy"]["discriminator"]["mapping"],
        )
        self.assertEqual(
            {
                "memory-floor": mapped("AdminComputeMemoryFloorPolicyCreate"),
                "memory-ceiling": mapped("AdminComputeMemoryCeilingPolicyCreate"),
                "owner": mapped("AdminComputeOwnerPolicyCreate"),
                "time-window": mapped("AdminComputeTimeWindowPolicyCreate"),
            },
            schemas["AdminComputePolicyCreate"]["discriminator"]["mapping"],
        )
        self.assertEqual(
            {
                "size-floor": mapped("AdminStorageSizeFloorPolicyCreate"),
                "size-ceiling": mapped("AdminStorageSizeCeilingPolicyCreate"),
                "owner": mapped("AdminStorageOwnerPolicyCreate"),
                "time-window": mapped("AdminStorageTimeWindowPolicyCreate"),
            },
            schemas["AdminStoragePolicyCreate"]["discriminator"]["mapping"],
        )

    def test_allocation_creation_redirects_with_location(self):
        for path in [
            "/admin/pools/compute/{poolUuid}/allocations",
            "/admin/pools/storage/{poolUuid}/allocations",
        ]:
            response = self.spec["paths"][path]["post"]["responses"]["303"]
            self.assertIn("Location", response["headers"])
            self.assertNotIn("content", response)


if __name__ == "__main__":
    unittest.main()
