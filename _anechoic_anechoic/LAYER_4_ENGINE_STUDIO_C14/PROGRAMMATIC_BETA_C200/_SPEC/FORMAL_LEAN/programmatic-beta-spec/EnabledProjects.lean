namespace Anechoic.Programmatic

structure GlobalProjectSettings where
  enabled_projects : List String
  deriving DecidableEq, Repr

/-- Read the Project Manifest at each listed root before starting that Project. -/
def startupProjectRoots (settings : GlobalProjectSettings) : List String :=
  settings.enabled_projects.eraseDups

example : startupProjectRoots ⟨["/a", "/b", "/a"]⟩ = ["/a", "/b"] := by decide
example : startupProjectRoots ⟨[]⟩ = [] := by decide

end Anechoic.Programmatic
