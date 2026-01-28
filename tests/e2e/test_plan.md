## Role
- Role has no access to door:
    access denied
- Role had access, then access is revoked:
    all users with that role should not have access to the door
- Role has access, then role deleted:
    access denied

## Door
- Door is assigned to role, then door deleted.
    access denied
- new door created, assigned to role:
    all users with that role should have access

## User
- Door assigned to a role, new user created with that role
    access granted

- user inactive:
    access denied
- user re-active
    access granted
- user terminated:
    access denied

## card
- new card created and assigned to user already having a card
    assess granted



Access Card (Missing but Critical)

    Card inactive

        card inactive → access denied

    Card reactivated

        card reactivated → access granted

    Card deleted

        deleted card UID → access denied

    Card reassigned to another user

        old user → access denied

        new user → access granted

    Multiple cards for same user

        any active card → access granted

    Card created for inactive user

        access denied (even if card is active)

👤 User + Role Transitions (E2E Gold)

    User role changed

        old role door → access denied

        new role door → access granted

    User role removed (null role)

        access denied for all doors

    User deleted

        access denied for all cards linked to user

    User deleted → card reused

        card reassigned to new user → access granted

🧱 Role Edge Flows

    Role deleted → recreated with same name

        old users → access denied

        new users → access granted

    Multiple roles with overlapping doors

        user with role A → access granted only for A doors

    Role without doors

        all users → access denied

🚪 Door Edge Flows

    Door reassigned to different role

        old role users → access denied

        new role users → access granted

    Multiple doors, partial access

        door A → granted

        door B → denied

    Invalid door ID

        access denied with correct reason

🔄 Full Lifecycle Scenarios (Very Strong for Interview)

    End-to-end lifecycle

        create role → door → user → card → access granted

        deactivate user → denied

        reactivate user → granted

        revoke door → denied

        reassign door → granted

        terminate user → denied

    System recovery scenario

        delete role → recreate role → reassign door → access restored

❌ Invalid / Abuse Scenarios (Security)

    Random card UID

        access denied

    Valid card + wrong door

        access denied

    Card belongs to user with no role

        access denied

    Concurrent card + door mismatch

        correct reason returned (important!)

⭐ High-Value Final Picks (If You Limit to 5)

If you want only 5 killer E2E tests, pick these:

    User role changed → access switches correctly

    Card reassigned → old user denied, new user granted

    Role deleted → all access revoked

    User lifecycle (active → inactive → terminated)

    Full lifecycle happy → broken → recovered

If you want next:

    I can convert these into exact pytest test functions

    Or help you name + group them for CI readability

    Or decide which E2E tests belong in v1 vs v2




1. The "New Hire" Onboarding Flow (Happy Path)

This test ensures that the administrative chain works from start to finish.

    Steps:

        Create a Role (e.g., "Engineering").

        Create a Door (e.g., "Server Room").

        Link the Role to the Door.

        Create a User and assign the "Engineering" Role.

        Issue an Access Card to that User.

    Verification: Call the /access/check endpoint with the new Card ID and Door ID. It must return GRANTED.

2. The "Immediate Termination" Flow (Security Critical)

This is the most important security case for an office system.

    Steps:

        Identify an existing active User with a Card and Door access.

        Update User status to TERMINATED.

    Verification: Call /access/check. Even though the Card is "Active" and the Role has permission, the result must be DENIED because the User is terminated.

3. The "Lost Card" Scenario

Testing the state machine of the hardware (cards) independently of the user.

    Steps:

        Identify a User who currently has access to a Door.

        Update the Access Card status to LOST or INACTIVE.

    Verification: Call /access/check. Result must be DENIED. Then, issue a new card to the same user and verify access is GRANTED again.

4. Dynamic Permission Revocation

Testing that access changes propagate instantly without needing a user "re-login."

    Steps:

        Ensure "HR" role has access to the "Finance Room."

        Verify a User with "HR" role gets GRANTED.

        Delete the Role-Door mapping for HR -> Finance Room.

    Verification: Call /access/check for that same user. Result must now be DENIED.

5. Multi-Floor Access Logic

Validating that the "Office Layout" logic holds up.

    Steps:

        Create "Floor 1 Admin" and "Floor 2 Admin" roles.

        Assign a User to "Floor 1 Admin."

    Verification:

        Check access to Floor 1 Main Gate: GRANTED.

        Check access to Floor 2 Main Gate: DENIED.

6. The "Janitor/Contractor" Scheduled Access (Pre-v3)

Even in v1, you can simulate "Temporary" access.

    Steps:

        Create a "Cleaning Staff" role with access to all gates.

        Create a User, assign the role, and verify access.

        Update User status to INACTIVE (simulating "end of shift").

    Verification: Access must be DENIED.

Summary of E2E Test Cases
Scenario	Primary Entity	Trigger Action	Expected Result
Onboarding	Role/User/Card	Complete Linkage	GRANTED
Termination	User	Status -> Terminated	DENIED
Lost Card	Card	Status -> Lost	DENIED
Revoke Role	Role-Door	Delete Mapping	DENIED
Role Swap	User	Change Role ID	New Permissions Apply
Inactive User	User	Status -> Inactive	DENIED
