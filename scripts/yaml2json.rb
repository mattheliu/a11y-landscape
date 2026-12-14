# Convert one YAML file to JSON on stdout (Ruby's built-in Psych; no gems needed).
# Usage: ruby -Eutf-8:utf-8 scripts/yaml2json.rb file.yml
require "yaml"
require "json"
require "date"
data = YAML.safe_load(File.read(ARGV.fetch(0), encoding: "utf-8"), permitted_classes: [Date, Time], aliases: false)
puts JSON.generate(data)
