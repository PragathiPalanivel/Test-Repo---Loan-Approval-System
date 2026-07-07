"""Example usage of the Loan Approval System."""
import asyncio
import json
import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from config import get_settings
from orchestration.workflow_graph import LoanApprovalOrchestrator
from api.database import init_database, save_application_result


async def main():
    """Run example loan application through the system."""

    print("=" * 70)
    print("🏦 Multi-Agent Loan Approval System - Example Usage")
    print("=" * 70)
    print()

    # Initialize
    settings = get_settings()
    init_database()
    orchestrator = LoanApprovalOrchestrator(
        api_key=settings.anthropic_api_key,
        model=settings.llm_model,
    )

    # Example applications
    examples = [
        {
            "name": "Approved Application",
            "data": {
                "applicant_id": "APPROVED_001",
                "age": 35,
                "income": 75000,
                "employment_type": "salaried",
                "credit_score": 750,
                "loan_amount": 150000,
                "tenure_months": 60,
                "existing_liabilities": 15000,
                "location": "New York",
            },
        },
        {
            "name": "Rejected Application",
            "data": {
                "applicant_id": "REJECTED_001",
                "age": 28,
                "income": 25000,
                "employment_type": "contract",
                "credit_score": 580,
                "loan_amount": 200000,
                "tenure_months": 60,
                "existing_liabilities": 40000,
                "location": "Remote",
            },
        },
        {
            "name": "Manual Review Application",
            "data": {
                "applicant_id": "REVIEW_001",
                "age": 45,
                "income": 70000,
                "employment_type": "self_employed",
                "credit_score": 680,
                "loan_amount": 120000,
                "tenure_months": 48,
                "existing_liabilities": 25000,
                "location": "California",
            },
        },
    ]

    # Process each example
    for i, example in enumerate(examples, 1):
        print(f"\n{'—' * 70}")
        print(f"📋 Example {i}: {example['name']}")
        print(f"{'—' * 70}")

        print("\n📤 Submitting Application:")
        print(json.dumps(example["data"], indent=2))

        print("\n⏳ Processing... (This may take 10-15 seconds)")
        state = await orchestrator.process_application(example["data"])

        # Save to database
        save_application_result(state)

        print("\n✅ Processing Complete!\n")
        print(f"Application ID: {state.application.application_id}")
        print(f"Applicant ID: {state.application.applicant_id}")
        print(f"Status: {state.status}")
        print(f"Final Decision: {state.final_decision or 'Pending'}")
        print(f"Risk Score: {state.risk_score if state.risk_score is not None else 'N/A'}")
        print(f"Confidence Level: {state.confidence_level if state.confidence_level is not None else 'N/A'}")
        print(f"Case ID: {state.case_id or 'N/A'}")

        if state.decision_output:
            print(f"\n📊 Decision Details:")
            print(f"  Explanation: {state.decision_output.get('explanation', 'N/A')}")
            if state.decision_output.get("key_decision_factors"):
                print(f"  Key Factors:")
                for factor in state.decision_output.get("key_decision_factors", []):
                    print(f"    • {factor}")

        if state.errors:
            print(f"\n⚠️  Warnings/Errors:")
            for error in state.errors:
                print(f"  • {error}")

        print(f"\n📝 Audit Trail ({len(state.audit_trail)} entries):")
        for entry in state.audit_trail:
            print(f"  • {entry['timestamp']}: {entry['type']}")

    print("\n" + "=" * 70)
    print("✨ Example execution completed successfully!")
    print("=" * 70)
    print("\n📊 To view API documentation:")
    print("  1. Start the API: python api/main.py")
    print("  2. Visit: http://localhost:8000/docs\n")
    print("💬 To use the Streamlit UI:")
    print("  1. Start the API: python api/main.py")
    print("  2. In another terminal: streamlit run ui/app.py")
    print("  3. Visit: http://localhost:8501\n")


if __name__ == "__main__":
    asyncio.run(main())
