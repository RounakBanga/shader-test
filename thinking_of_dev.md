The process will be like so:
- CLI harness that accepts various parameters and can switch between shaders has been created
- Oracle will be completed that has a few inputs and is deterministic for them. 
- dockerfile that can run tests and install all required dependancies
- tests that measure specific values
- camera config for the imits that will be presented to the agent
- To create is an algo that actually works within those bounds and sweeps through different params while keeping others constant to provide a good sample space
- The agent will create a shader.frag that will be referenced by the tests and evaluated against benchmarks. 
- The strat will be to hold out samples at random intervals in the training and use them at runtime. 
- We also need some failing tests that assure us that failures also occur at the expected points. 


- Sample creation seed is 1337
- testing seed shall be 19272(added?)

- Update dockerfile to accomodate the agent's shader

Instead of giving an agent one intertwined camera trajectory, give it a small "calibration dataset":
