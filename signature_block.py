"""
Signature block generator for legal documents.
"""
from typing import List
from models import Party


class SignatureBlockGenerator:
    """Generates signature blocks for parties."""
    
    @staticmethod
    def generate(parties: List[Party], include_witnesses: bool = False) -> str:
        """Generate signature block for parties.
        
        Args:
            parties: List of parties to include in signature block
            include_witnesses: Whether to include witness signature lines
            
        Returns:
            Formatted signature block string
        """
        signature_lines = []
        
        # Party signatures
        signature_lines.append("IN WITNESS WHEREOF, the parties have executed this Agreement as of the date")
        signature_lines.append("first written above.")
        signature_lines.append("")
        
        # Create signature lines for parties
        # Format: Two columns side by side
        max_name_length = max(len(party.name) for party in parties) if parties else 20
        line_length = max(40, max_name_length + 10)
        
        # For 2 parties, display side by side
        if len(parties) == 2:
            party1 = parties[0]
            party2 = parties[1]
            
            # Signature lines
            sig_line1 = "_" * line_length
            sig_line2 = "_" * line_length
            signature_lines.append(f"{sig_line1}          {sig_line2}")
            
            # Names
            name_line1 = party1.name.ljust(line_length)
            name_line2 = party2.name.ljust(line_length)
            signature_lines.append(f"{name_line1}          {name_line2}")
            signature_lines.append("")
            
            # Date lines
            date_line1 = "Date: _______________".ljust(line_length)
            date_line2 = "Date: _______________".ljust(line_length)
            signature_lines.append(f"{date_line1}          {date_line2}")
        else:
            # For more than 2 parties, display vertically
            for party in parties:
                sig_line = "_" * line_length
                signature_lines.append(sig_line)
                signature_lines.append(party.name)
                signature_lines.append("")
                signature_lines.append("Date: _______________")
                signature_lines.append("")
        
        # Witness signatures if requested
        if include_witnesses:
            signature_lines.append("")
            signature_lines.append("WITNESSES:")
            signature_lines.append("")
            
            if len(parties) == 2:
                sig_line = "_" * line_length
                signature_lines.append(f"{sig_line}          {sig_line}")
                signature_lines.append("Witness 1".ljust(line_length) + "          " + "Witness 2".ljust(line_length))
                signature_lines.append("")
                date_line = "Date: _______________".ljust(line_length)
                signature_lines.append(f"{date_line}          {date_line}")
            else:
                for i in range(1, 3):
                    sig_line = "_" * line_length
                    signature_lines.append(sig_line)
                    signature_lines.append(f"Witness {i}")
                    signature_lines.append("")
                    signature_lines.append("Date: _______________")
                    signature_lines.append("")
        
        return "\n".join(signature_lines)
    
    @staticmethod
    def generate_minimal(parties: List[Party]) -> str:
        """Generate minimal signature block (just names and lines).
        
        Args:
            parties: List of parties
            
        Returns:
            Minimal signature block
        """
        lines = []
        
        if len(parties) == 2:
            line_length = 30
            sig_line = "_" * line_length
            lines.append(f"{sig_line}          {sig_line}")
            lines.append(f"{parties[0].name.ljust(line_length)}          {parties[1].name.ljust(line_length)}")
            lines.append("")
            lines.append(f"{'Date: _______________'.ljust(line_length)}          {'Date: _______________'.ljust(line_length)}")
        else:
            for party in parties:
                lines.append("_" * 40)
                lines.append(party.name)
                lines.append("Date: _______________")
                lines.append("")
        
        return "\n".join(lines)

