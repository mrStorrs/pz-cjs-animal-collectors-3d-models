Events.OnGameStart.Add(function()
    if not Viewpoint.ModelPacks.register("cjsAnimalCollectors3DModels", "media/models/package.properties") then
        error("[cjsAnimalCollectors3DModels] Model registration failed")
    end
end)
