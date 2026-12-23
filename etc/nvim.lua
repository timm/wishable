-- default from wishable/Makefile: tinker away (rm me to restore)
vim.opt.expandtab   = true
vim.opt.shiftwidth  = 2
vim.opt.tabstop     = 2
vim.opt.number      = true
vim.opt.relativenumber = true       -- other lines: distance from here
vim.opt.wrap        = false
vim.opt.ignorecase  = true
vim.opt.smartcase   = true
vim.opt.colorcolumn = "75"
vim.opt.clipboard   = "unnamedplus"  -- yank <-> system clipboard
vim.opt.hlsearch    = true
vim.opt.inccommand  = "split"        -- :%s/old/new previews as you type
vim.opt.cursorline  = true           -- highlight the cursor's line
vim.opt.list        = true           -- show tabs and trailing spaces
vim.opt.undofile    = true
vim.opt.mouse       = "a"            -- click, drag splits, scroll
-- paths: from bashrc, else the repo root and its .cache/
local me   = vim.fn.fnamemodify(debug.getinfo(1, "S").source:sub(2), ":h")
local Here  = os.getenv("Here") or
             vim.fn.systemlist({"git", "-C", me, "rev-parse", "--show-toplevel"})[1]
local Cache = os.getenv("Cache") or Here .. "/.cache"
for _, d in ipairs({"undo", "swap", "backup"}) do vim.fn.mkdir(Cache .. "/" .. d, "p") end
vim.opt.undodir     = Cache .. "/undo"
vim.opt.directory   = Cache .. "/swap"
vim.opt.backupdir   = Cache .. "/backup"
-- status: grandparent/parent/file, then line/lines:col and percent
vim.opt.statusline  = "%{expand('%:p:h:h:t')}/%{expand('%:p:h:t')}/%t" ..
                      " %m %r %=%l/%L:%c %p%%"
vim.opt.laststatus  = 2              -- each split: its own bar, its file
vim.cmd [[autocmd BufReadPost * silent! normal! g`"]]
vim.cmd [[syntax on]]
vim.cmd [[colorscheme lunaperche]]
-- :Lex = file tree in a narrow left panel, no help text on top
vim.g.netrw_banner    = 0
vim.g.netrw_liststyle = 3            -- tree: folders open in place
vim.g.netrw_winsize   = 25           -- percent of the screen
-- splits: | beside, - below; ctrl-arrows move between them
vim.keymap.set("n", "|", ":vsplit<CR>")
vim.keymap.set("n", "-", ":split<CR>")
vim.keymap.set("n", "<C-Left>",  "<C-w>h")
vim.keymap.set("n", "<C-Right>", "<C-w>l")
vim.keymap.set("n", "<C-Up>",    "<C-w>k")
vim.keymap.set("n", "<C-Down>",  "<C-w>j")
-- alt-h: the menu; q closes it
local function menu()
  local lines = {}
  for _, l in ipairs(vim.fn.readfile(Here .. "/etc/cheat")) do
    lines[#lines + 1] = (l:gsub("{[tkdx]}", "")) end
  vim.cmd("botright new")
  vim.api.nvim_buf_set_lines(0, 0, -1, false, lines)
  vim.cmd("resize 13")
  vim.bo.buftype, vim.bo.modifiable = "nofile", false
  vim.wo.number, vim.wo.colorcolumn = false, ""
  vim.fn.matchadd("Title",     [[wishable]])
  vim.fn.matchadd("Statement", [[\v(alt|ctrl)-\S+|^ +[|-] ]])
  vim.fn.matchadd("Function",  [[\v<(vi|help|check|pdf|view|pdfs|loc|watch|push)>]])
  vim.fn.matchadd("Comment",   [[\v\(.{-}\)|─+]])
  vim.keymap.set("n", "q", ":close<CR>", {buffer = true})
end
vim.keymap.set("n", "<A-h>", menu)
