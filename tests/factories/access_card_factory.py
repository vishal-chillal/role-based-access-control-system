"""
Helper factory functions for creating access card payloads for testing.
"""
import uuid

def build_access_card_payload(
    prefix: str = "test_", user_id: int = 1, is_active: bool=True):
    """
    Helper function to build a access card creation payload.
    
    
    Args:
        prefix (str): Prefix for the card uid.
        user_id (int): User ID to link access card to the user.
        is_active (bool): boolean state of the card.
        
    returns:
        Payload(dict)
    """
    card_uid = f"{prefix}card-" + str(uuid.uuid4())[:30]
    payload = {
        "card_uid": card_uid,
        "user_id": user_id,
        "is_active": is_active
    }
    return payload