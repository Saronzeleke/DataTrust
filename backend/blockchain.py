# In backend/blockchain.py
from substrateinterface import SubstrateInterface, Keypair

def push_to_chain(record_id: int, file_hash: str, metadata_hash: str):
    try:
        substrate = SubstrateInterface(url="ws://127.0.0.1:9944")
        keypair = Keypair.create_from_mnemonic(config.SUBSTRATE_SEED)
        
        # Fetch current nonce
        nonce = substrate.query("System", "Account", [keypair.ss58_address])["nonce"].value
        
        call = substrate.compose_call(
            call_module="DataTrust",
            call_function="store_hash",
            call_params={"record_id": record_id, "file_hash": file_hash, "metadata_hash": metadata_hash}
        )
        extrinsic = substrate.create_signed_extrinsic(call=call, keypair=keypair, nonce=nonce)
        receipt = substrate.submit_extrinsic(extrinsic)
        return receipt
    except Exception as e:
        logger.error(f"Blockchain push failed: {str(e)}")
        raise