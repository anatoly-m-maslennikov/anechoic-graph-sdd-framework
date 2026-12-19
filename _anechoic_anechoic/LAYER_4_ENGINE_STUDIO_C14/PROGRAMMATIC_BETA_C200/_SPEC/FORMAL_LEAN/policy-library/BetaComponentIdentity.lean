namespace Anechoic.Programmatic

structure AuthoredComponentIdentity where
  component_id : String
  parent : String
  name : String
  ordered : Bool
  layer : Option Nat
  viewpoint_whitelist : List String

end Anechoic.Programmatic
