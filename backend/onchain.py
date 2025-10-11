from substrateinterface import SubstrateInterface, Keypair
import json
import logging
import os
from typing import Dict, List
import time

logger = logging.getLogger("datatrust.onchain")

class PolkadotInterface:
    def __init__(self, node_url: str = "wss://westend-rpc.polkadot.io"):
        self.node_url = node_url
        try:
            self.substrate = SubstrateInterface(url=node_url, auto_reconnect=True)
            self.keypair = Keypair.create_from_uri(os.getenv("SUBSTRATE_SEED", "//Alice"))
            logger.info("PolkadotInterface initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize PolkadotInterface: {e}")
            raise

    def anchor_dataset(self, file_hash: str, metadata: Dict, max_retries: int = 3) -> Dict:
        """Anchor dataset on Polkadot with mock pallet or remark."""
        for attempt in range(max_retries):
            try:
                try:
                    call = self.substrate.compose_call(
                        call_module="DataTrustPallet",
                        call_function="anchor_dataset",
                        call_params={
                            "file_hash": file_hash,
                            "metadata": json.dumps(metadata, default=str),
                            "trust_score": float(metadata.get("trust_score", 0.0))
                        }
                    )
                except:
                    remark_data = f"DataTrust:{file_hash}:{json.dumps(metadata, default=str)}"
                    call = self.substrate.compose_call(
                        call_module="System",
                        call_function="remark_with_event",
                        call_params={"remark": remark_data}
                    )
                
                extrinsic = self.substrate.create_signed_extrinsic(call=call, keypair=self.keypair)
                receipt = self.substrate.submit_extrinsic(extrinsic, wait_for_inclusion=True)
                logger.info(f"Anchored dataset {file_hash} with tx {receipt.extrinsic_hash}")
                return {
                    "tx_hash": receipt.extrinsic_hash,
                    "block": receipt.block_hash,
                    "timestamp": self.substrate.query("Timestamp", "Now").value
                }
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1} failed to anchor dataset {file_hash}: {e}")
                if attempt == max_retries - 1:
                    logger.error(f"Max retries reached for {file_hash}")
                    raise
                time.sleep(2 ** attempt)

    def query_dataset_history(self, file_hash: str) -> List[Dict]:
        """Query historical anchoring events for a dataset."""
        try:
            events = self.substrate.query_events(block_hash=None, module="System", event="Remarked")
            history = []
            for event in events:
                remark = event["attributes"].get("remark", "")
                if f"DataTrust:{file_hash}:" in remark:
                    metadata = json.loads(remark.split(f"DataTrust:{file_hash}:")[1], strict=False)
                    history.append({
                        "block_hash": event["block_hash"],
                        "extrinsic_hash": event["extrinsic_hash"],
                        "timestamp": self.substrate.query("Timestamp", "Now", block_hash=event["block_hash"]).value,
                        "metadata": metadata
                    })
            logger.info(f"Found {len(history)} events for {file_hash}")
            return history
        except Exception as e:
            logger.error(f"Failed to query dataset history for {file_hash}: {e}")
            return []