-- This file needs to have same structure as nvconfig.lua
-- https://github.com/NvChad/ui/blob/v3.0/lua/nvconfig.lua
-- Please read that file to know all available options :(

---@type ChadrcConfig
local M = {}

local class = vim.fn.systemlist({ "yadm", "config", "--get", "local.class" })[1]

M.base46 = {
  theme = class == "night" and "catppuccin" or "oceanic-light",
  transparency = true,

  hl_add = {
    RenderMarkdownH1Bg = { bg = "#E9D3D8" },
    RenderMarkdownH2Bg = { bg = "#E9D3D8" },
    RenderMarkdownH3Bg = { bg = "#E9D3D8" },
    RenderMarkdownH4Bg = { bg = "#E9D3D8" },
    RenderMarkdownH5Bg = { bg = "#E9D3D8" },
    RenderMarkdownH6Bg = { bg = "#E9D3D8" },
  },

  ---@diagnostic disable
  changed_themes = {
    ["oceanic-next-light"] = {
      base_16 = {
        base02 = "#E4CDD3",
      },
      base_30 = {
        grey = "#98A0A9",
        grey_fg = "#65737E",
        light_grey = "#8A9199",
        line = "#98A0A9",
      },
    },
  },
  ---@diagnostic disable
}

M.ui = {
  -- tabufline = { enabled = false },
  -- statusline = { theme = "vscode_colored" },
  cmp = { style = "default" },
}

return M
