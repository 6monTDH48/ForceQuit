UnityEditor.AssetDatabase.Refresh();
return "refresh demandé, assets sous _Project : " + UnityEditor.AssetDatabase.FindAssets("", new[]{"Assets/_Project"}).Length;
