import os
from substrateinterface import SubstrateInterface, Keypair
import logging
from typing import Optional

logger = logging.getLogger("datatrust")

class PolkadotInterface:
    def __init__(self):
        self.substrate = SubstrateInterface(
            url=os.getenv("SUBSTRATE_URL", "wss://westend-rpc.polkadot.io"),
            type_registry_preset="westend"
        )
        try:
            self.keypair = Keypair.create_from_mnemonic(
                os.getenv("WALLET_MNEMONIC"),
                crypto_type=0  # SR25519
            )
            logger.info("Initialized Polkadot/Substrate interface")
        except Exception as e:
            logger.error(f"Failed to initialize keypair: {str(e)}")
            raise

    def push_to_chain(self, file_hash: str, metadata_hash: Optional[str]) -> str:
        try:
            call = self.substrate.compose_call(
                call_module="System",
                call_function="remark",
                call_params={"remark": f"DataTrust:{file_hash}:{metadata_hash or ''}"}
            )
            extrinsic = self.substrate.create_signed_extrinsic(
                call=call,
                keypair=self.keypair
            )
            receipt = self.substrate.submit_extrinsic(extrinsic)
            tx_hash = receipt.extrinsic_hash
            logger.info(f"Transaction submitted: {tx_hash}")
            return tx_hash
        except Exception as e:
            logger.error(f"Failed to push to chain: {str(e)}")
            raise

    def verify_on_chain(self, file_hash: str) -> dict:
        try:
            events = self.substrate.query("System", "Events")
            for event in events:
                if event.value["event_id"] == "Remark" and file_hash in str(event.value["event_data"]):
                    return {
                        "verified": True,
                        "metadata_hash": event.value["event_data"].split(":")[-1],
                        "timestamp": event.value["block_timestamp"]
                    }
            return {"verified": False, "message": "Hash not found on chain"}
        except Exception as e:
            logger.error(f"Verification failed: {str(e)}")
            return {"verified": False, "error": str(e)}