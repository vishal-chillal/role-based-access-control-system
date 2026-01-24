# """
# Integration tests for Role-Door API endpoints.
# - Assigning doors to roles via API.
# - Revoking doors from roles via API.
# - Listing doors for a role via API.
# """

# import pytest
# from assertpy import assert_that
# from fastapi.testclient import TestClient

# from app.core.constants import RoleDoorMappingReason
# from app.main import app

# client = TestClient(app)


# def test_assigning_list_revoke_role_door_api(role_and_door_factory):
#     """Test assigning, listing, and revoking doors for a role via API."""

#     roles, doors = role_and_door_factory(
#         client=client, roles=1, doors=2, prefix="test_api_"
#     )
#     role_id = roles[0]
#     door_id = doors[0]
#     door_id_2 = doors[1]

#     # Assign door to role
#     response = client.post(f"/api/v1/roles/{role_id}/doors/{door_id}")
#     assert_that(201).described_as(
#         "Assign door to role API should return 201"
#     ).is_equal_to(response.status_code)
#     assert_that(response.json()).described_as(
#         "Response should indicate MAPPING_GRANTED"
#     ).is_equal_to(RoleDoorMappingReason.MAPPING_GRANTED)

#     # List doors for role
#     response = client.get(f"/api/v1/roles/{role_id}/doors")
#     assert_that(200).described_as(
#         "List doors for role API should return 200"
#     ).is_equal_to(response.status_code)
#     doors_list = response.json()
#     assert_that(doors_list).described_as(
#         "Doors list should contain one door"
#     ).is_length(1)
#     assert_that(doors_list[0]["door_id"]).described_as(
#         "Listed door id should match assigned door id"
#     ).is_equal_to(door_id)

#     # Assign second door to role
#     response = client.post(f"/api/v1/roles/{role_id}/doors/{door_id_2}")
#     assert_that(201).described_as(
#         "Assign second door to role API should return 201"
#     ).is_equal_to(response.status_code)

#     # List doors for role again
#     response = client.get(f"/api/v1/roles/{role_id}/doors")
#     assert_that(200).described_as(
#         "List doors for role API after second assignment should return 200"
#     ).is_equal_to(response.status_code)
#     doors_list = response.json()
#     assert_that(doors_list).described_as(
#         "Doors list should contain two doors"
#     ).is_length(2)
#     assert_that([door["door_id"] for door in doors_list]).described_as(
#         "Listed door ids should match assigned door ids"
#     ).contains(door_id, door_id_2)

#     # Revoke first door from role
#     response = client.delete(f"/api/v1/roles/{role_id}/doors/{door_id}")
#     assert_that(200).described_as(
#         "Revoke door from role API should return 200"
#     ).is_equal_to(response.status_code)

#     # Verify revocation by listing again
#     response = client.get(f"/api/v1/roles/{role_id}/doors")
#     assert_that(200).described_as(
#         "List doors for role after revocation should return 200"
#     ).is_equal_to(response.status_code)
#     doors_list_after_revoke = response.json()
#     assert_that(doors_list_after_revoke).described_as(
#         "Doors list should contain one door after revocation"
#     ).is_length(1)


# @pytest.mark.parametrize("operation", ["CREATE", "DELETE", "LIST"])
# def test_invalid_entity(role_and_door_factory, operation):
#     """
#     Test invalid role or door
#     """
#     _, doors = role_and_door_factory(
#         client=client, roles=1, doors=1, prefix="test_api_invalid_"
#     )
#     door_id = doors[0]

#     if operation == "CREATE":
#         invalid_role_id = 9999999
#         # Assign door to role
#         response = client.post(
#             f"/api/v1/roles/{invalid_role_id}/doors/{door_id}"
#         )

#         assert_that(404).described_as(
#             "Role door mapping creation should give 404 for invalid role"
#         ).is_equal_to(response.status_code)
#         assert_that("ROLE_NOT_FOUND").described_as(
#             "Role door mapping creation should return reason: Role not found"
#         ).is_equal_to(response.json()["detail"]["reason"])

#     elif operation == "DELETE":
#         invalid_role_id = 9999999
#         # Assign door to role
#         response = client.delete(
#             f"/api/v1/roles/{invalid_role_id}/doors/{door_id}"
#         )

#         assert_that(404).described_as(
#             "Role door mapping creation should give 404 for invalid role"
#         ).is_equal_to(response.status_code)
#         assert_that("ROLE_NOT_FOUND").described_as(
#             "Role door mapping creation should return reason: Role not found"
#         ).is_equal_to(response.json()["detail"]["reason"])

#     elif operation == "LIST":
#         invalid_role_id = 9999999
#         # Assign door to role
#         response = client.get(f"/api/v1/roles/{invalid_role_id}/doors/")

#         assert_that(404).described_as(
#             "Role door mapping creation should give 404 for invalid role"
#         ).is_equal_to(response.status_code)
#         assert_that("ROLE_NOT_FOUND").described_as(
#             "Role door mapping creation should return reason: Role not found"
#         ).is_equal_to(response.json()["detail"]["reason"])
