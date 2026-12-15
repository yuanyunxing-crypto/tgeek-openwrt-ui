-- Adapter contract for existing verified read-only protocol implementations.
-- A provider is injected, not called by shell or guessed from vendor name.
-- Its output is the existing TGEEK normalized snapshot, not raw HTTP bytes.
return function(provider)
 assert(type(provider)=='function')
 return function(target,now)
  return provider(target,now)
 end
end
