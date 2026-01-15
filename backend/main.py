"""
Main entry point for the Persona Distiller backend application.
"""

import sys
import json
from typing import Optional
from backend.config import Config
from backend.schemas.input import PersonaInput
from backend.agents.identity_resolver import IdentityResolver
from backend.agents.clarification_agent import ClarificationAgent
from backend.agents.data_harvester import DataHarvester
from backend.agents.signal_extractor import SignalExtractor
from backend.agents.persona_synthesizer import PersonaSynthesizer


def get_user_input() -> PersonaInput:
    """Collect input from user via CLI."""
    print("\n=== Persona Distiller Input ===\n")
    name = input("Name (required): ").strip()
    role = input("Role (optional): ").strip()
    description = input("Description/Context (optional): ").strip()
    links_input = input("Profile Links (comma separated, optional): ").strip()
    
    profile_links = []
    if links_input:
        profile_links = [link.strip() for link in links_input.split(",") if link.strip()]
        
    return PersonaInput(
        name=name if name else None,
        role=role if role else None,
        description=description if description else None,
        profile_links=profile_links if profile_links else None
    )


def main():
    """Main application entry point."""
    print("Initializing Persona Distiller agents...")
    
    # Initialize agents
    identity_resolver = IdentityResolver()
    clarification_agent = ClarificationAgent()
    data_harvester = DataHarvester()
    signal_extractor = SignalExtractor()
    persona_synthesizer = PersonaSynthesizer()
    
    # 1. Get Input
    try:
        user_input = get_user_input()
    except Exception as e:
        print(f"Error validating input: {e}")
        return

    # 2. Resolve Identity
    print("\n[1/4] Resolving Identity...")
    resolution_result = identity_resolver.resolve(user_input)
    
    if not resolution_result["can_proceed"]:
        print("\nAmbiguous Identity detected.")
        print(f"Reason: {resolution_result.get('reason')}")
        print(f"Ambiguity Score: {resolution_result.get('ambiguity_score')}")
        
        # Call Clarification Agent
        print("\nGenerating clarification questions...")
        clarification = clarification_agent.clarify(resolution_result)
        
        print("\n--- Clarification Needed ---")
        for i, q in enumerate(clarification.get("questions", []), 1):
            print(f"{i}. {q}")
            
        print("\nSuggestions:")
        for s in clarification.get("suggestions", []):
            print(f"- {s}")
            
        print("\nPlease run the application again with more specific details.")
        return

    resolved_identity = resolution_result["resolved_identity"]
    print(f"Identity Resolved: {resolved_identity['name']} ({resolved_identity.get('role') or 'Unknown Role'})")

    # 3. Harvest Data
    print("\n[2/4] Harvesting Data...")
    harvest_result = data_harvester.harvest(resolved_identity)
    print(f"Collected {harvest_result['total_chunks']} chunks from {len(harvest_result['queries_used'])} queries.")
    
    if harvest_result['total_chunks'] == 0:
        print("No data found. Exiting.")
        return

    # 4. Extract Signals
    print("\n[3/4] Extracting Behavioral Signals...", flush=True)
    try:
        extraction_result = signal_extractor.extract(harvest_result)
    except Exception as e:
        print(f"\nError during Signal Extraction: {e}")
        if hasattr(e, 'response') and e.response is not None:
             print(f"API Response: {e.response.text}")
        return
    print(f"Extracted {extraction_result['total_signals']} signals.")

    # 5. Synthesize Persona
    print("\n[4/4] Synthesizing Persona...", flush=True)
    try:
        persona = persona_synthesizer.synthesize(extraction_result)
    except Exception as e:
        print(f"\nError during Persona Synthesis: {e}")
        if hasattr(e, 'response') and e.response is not None:
             print(f"API Response: {e.response.text}")
        return
    
    # Output Result
    print("\n=== Generated Persona ===\n")
    print(json.dumps(persona, indent=2))
    
    # Save to file (optional convenience)
    output_filename = f"persona_{resolved_identity['name'].replace(' ', '_').lower()}.json"
    with open(output_filename, "w", encoding="utf-8") as f:
        json.dump(persona, f, indent=2)
    print(f"\nSaved to {output_filename}")


if __name__ == "__main__":
    main()
