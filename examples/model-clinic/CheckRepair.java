import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

import org.semanticweb.HermiT.ReasonerFactory;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.IRI;
import org.semanticweb.owlapi.model.OWLDataFactory;
import org.semanticweb.owlapi.model.parameters.AxiomAnnotations;
import org.semanticweb.owlapi.model.parameters.Imports;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;

class CheckRepair {
    private static IRI iri(String name) {
        return IRI.create("https://example.org/clinic#" + name);
    }

    private static final List<String> failures = new ArrayList<>();

    private static void check(String name, boolean ok) {
        System.out.println((ok ? "PASS " : "FAIL ") + name);
        if (!ok) failures.add(name);
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 1) {
            throw new IllegalArgumentException("Usage: CheckRepair.java <model.ttl>");
        }
        var manager = OWLManager.createOWLOntologyManager();
        var model = manager.loadOntologyFromOntologyDocument(Path.of(args[0]).toFile());
        var profile = new OWL2DLProfile().checkOntology(model);
        if (!profile.isInProfile()) throw new AssertionError(profile.getViolations());

        OWLDataFactory d = manager.getOWLDataFactory();
        var tool = d.getOWLClass(iri("Tool"));
        var site = d.getOWLClass(iri("Site"));
        var bench = d.getOWLClass(iri("MobileBench"));
        var ticketed = d.getOWLClass(iri("TicketedTool"));
        var drill = d.getOWLNamedIndividual(iri("drill"));
        var saw = d.getOWLNamedIndividual(iri("saw"));
        var somewhere = d.getOWLObjectSomeValuesFrom(d.getOWLObjectProperty(iri("locatedAt")), site);
        var ticket = d.getOWLClass(iri("Ticket"));
        var job7 = d.getOWLNamedIndividual(iri("job7"));
        var hasTicket = d.getOWLObjectProperty(iri("hasTicket"));
        var withTicket = d.getOWLObjectSomeValuesFrom(hasTicket, ticket);
        var drillType = d.getOWLClassAssertionAxiom(ticketed, drill);
        var criteria = d.getOWLObjectIntersectionOf(tool, withTicket);

        var r = new ReasonerFactory().createReasoner(model);
        try {
            if (!r.isConsistent()) throw new AssertionError("Inconsistent model. Check the individuals first.");
            System.out.println("PASS OWL 2 DL and consistent");
            check("A. Tools and sites stay disjoint", r.isEntailed(d.getOWLDisjointClassesAxiom(tool, site)));
            // An empty class is a subclass of every class. Test existence separately.
            boolean possible = r.isSatisfiable(bench);
            check("B. A mobile bench is possible", possible);
            check("C. A possible bench is a tool with a site", possible
                    && r.isEntailed(d.getOWLSubClassOfAxiom(bench, d.getOWLObjectIntersectionOf(tool, somewhere))));
            check("D. Every ticketed tool meets both criteria", r.isEntailed(d.getOWLSubClassOfAxiom(ticketed, criteria)));
            check("E. The criteria suffice for any tool", r.isEntailed(d.getOWLSubClassOfAxiom(criteria, ticketed)));
            check("F. The drill is classified", r.isEntailed(drillType));
            check("G. The saw is a tool and its ticket status is unknown",
                    r.isEntailed(d.getOWLClassAssertionAxiom(tool, saw))
                    && !r.isEntailed(d.getOWLClassAssertionAxiom(ticketed, saw))
                    && !r.isEntailed(d.getOWLClassAssertionAxiom(ticketed.getComplementNNF(), saw)));

            // Entailed facts can survive the loss of the original service record.
            var originalFacts = List.of(
                    d.getOWLClassAssertionAxiom(tool, drill),
                    d.getOWLClassAssertionAxiom(tool, saw),
                    d.getOWLObjectPropertyAssertionAxiom(hasTicket, drill, job7),
                    d.getOWLClassAssertionAxiom(ticket, job7));
            boolean intact = true;
            for (var fact : originalFacts) {
                if (!model.containsAxiom(fact, Imports.EXCLUDED, AxiomAnnotations.IGNORE_AXIOM_ANNOTATIONS)) {
                    System.out.println("Missing assertion / 缺少原始事实 " + fact);
                    intact = false;
                }
            }
            check("H. Keep the original tool types and the drill's job7 ticket", intact);
            check("I. No direct TicketedTool assertion for the drill",
                    !model.containsAxiom(drillType, Imports.EXCLUDED, AxiomAnnotations.IGNORE_AXIOM_ANNOTATIONS));
        } finally {
            r.dispose();
        }
        if (!failures.isEmpty()) throw new AssertionError("Review " + failures.size() + " failed checks");
    }
}
