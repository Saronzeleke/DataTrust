#from substrateinterface import Keypair
from substrateinterface.keypair import Keypair
kp = Keypair.create_from_mnemonic("wave tip leg poverty boring endorse slight inflict interest urban cram dizzy")
print(kp.ss58_address)
