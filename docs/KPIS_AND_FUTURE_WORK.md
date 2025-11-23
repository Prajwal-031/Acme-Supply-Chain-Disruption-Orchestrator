# KPIs and Future Work

## Key Performance Indicators (KPIs)
To measure the success of the Acme Supply Chain Disruption Orchestrator in a production environment, we track:

1.  **SLA Breach Reduction**: Target **30% reduction** in late deliveries for VIP customers.
2.  **Time to Mitigation**: Reduce the average time from disruption detection to resolution from **4 hours** to **<5 minutes**.
3.  **Automation Rate**: Achieve **80% automated resolution** for low-risk/low-cost disruptions.
4.  **Cost of Mitigation**: Track the average cost increase per mitigated order to ensure policy caps are effective.

## Future Roadmap

### Short Term (1-3 Months)
-   **Real Carrier Integration**: Replace mock APIs with real FedEx/DHL/Maersk APIs for live rates and booking.
-   **User Authentication**: Implement IBM App ID for Single Sign-On (SSO) and granular RBAC.

### Medium Term (3-6 Months)
-   **ML Risk Models**: Train a predictive model on historical shipment data to replace the rule-based Risk Engine.
-   **Multi-Channel Notifications**: Integrate WhatsApp and SMS (via Twilio) for instant customer updates.

### Long Term (6+ Months)
-   **Multi-Tenant SaaS**: Scale the architecture to support multiple SME tenants on a single instance.
-   **Advanced Prescriptive AI**: Use Reinforcement Learning to optimize mitigation strategies over time based on feedback.
