import FormalProcessing

namespace Anechoic.Programmatic.Endpoint

/-- A removed live row can be routed from its stored section key alone.
    Admitted templates sharing the section never assign it to different builders. -/
theorem section_keeps_builder_on_removal (left right : ManifestKind) (part : Section)
    (leftBuilder rightBuilder : FormalKind)
    (assignedLeft : sectionBuilder left part = some leftBuilder)
    (assignedRight : sectionBuilder right part = some rightBuilder) :
    leftBuilder = rightBuilder := by
  cases left <;> cases right <;> cases part <;>
    simp_all [sectionBuilder, defaultSectionOwner]

end Anechoic.Programmatic.Endpoint
