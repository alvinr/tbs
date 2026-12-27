# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
# sketchup_standin.rb — runs a generated model .rb without SketchUp and writes what SketchUp would hold as JSON: the
# component tree, tags, scenes (visible tags + camera), text labels and Dynamic Component attributes.
#
#     ruby sketchup_standin.rb MODEL.rb OUT.json
#
# Lengths stay in mm. A leaf group keeps its solid's id (the "#@b3d:N" comment backend.py leaves) and its bounds; shapes the
# script draws by hand keep their faces, so the caller can build them.
require 'json'

class Numeric
  def mm; self; end
  def degrees; self * Math::PI / 180; end
  def to_mm; self; end
end

module Geom
  class Vector3d
    attr_accessor :x, :y, :z
    def initialize(x = 0, y = 0, z = 0)
      x, y, z = x.to_a if x.respond_to?(:to_a)
      @x, @y, @z = x.to_f, y.to_f, z.to_f
    end
    def to_a; [x, y, z]; end
    def [](i); to_a[i]; end
    def length; Math.sqrt(x * x + y * y + z * z); end
    def length=(l); k = l / length; @x *= k; @y *= k; @z *= k; end
    def normalize!; self.length = 1.0; self; end
    def normalize; Vector3d.new(x, y, z).normalize!; end
    def dot(o); o = o.to_a; x * o[0] + y * o[1] + z * o[2]; end
    alias_method :%, :dot
    def cross(o); a, b, c = o.to_a; Vector3d.new(y * c - z * b, z * a - x * c, x * b - y * a); end
    alias_method :*, :cross
    def reverse; Vector3d.new(-x, -y, -z); end
    def +(o); a = o.to_a; Vector3d.new(x + a[0], y + a[1], z + a[2]); end
    def -(o); a = o.to_a; Vector3d.new(x - a[0], y - a[1], z - a[2]); end
  end
  class Point3d
    attr_accessor :x, :y, :z
    def initialize(x = 0, y = 0, z = 0)
      x, y, z = x.to_a if x.respond_to?(:to_a)
      @x, @y, @z = x.to_f, y.to_f, z.to_f
    end
    def to_a; [x, y, z]; end
    def [](i); to_a[i]; end
    def offset(v, d = nil)
      a = v.to_a; k = d ? d / Math.sqrt(a[0]**2 + a[1]**2 + a[2]**2) : 1
      Point3d.new(x + a[0] * k, y + a[1] * k, z + a[2] * k)
    end
    def distance(o); a = o.to_a; Math.sqrt((x - a[0])**2 + (y - a[1])**2 + (z - a[2])**2); end
    def transform(t); t.apply(self); end
    def -(o); a = o.to_a; Vector3d.new(x - a[0], y - a[1], z - a[2]); end
    def +(o); a = o.to_a; Point3d.new(x + a[0], y + a[1], z + a[2]); end
    def vector_to(o); a = o.to_a; Vector3d.new(a[0] - x, a[1] - y, a[2] - z); end
  end
  class Transformation
    attr_reader :m                                    # 3 rows of 4
    IDENT = [[1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 1.0, 0]]
    def initialize(m = IDENT)
      @m = m.is_a?(Point3d) || m.is_a?(Vector3d) ? [[1.0, 0, 0, m.x], [0, 1.0, 0, m.y], [0, 0, 1.0, m.z]] : m
    end
    def self.translation(v); a = v.to_a; new([[1.0, 0, 0, a[0].to_f], [0, 1.0, 0, a[1].to_f], [0, 0, 1.0, a[2].to_f]]); end
    def self.rotation(p, axis, ang)
      u = Vector3d.new(axis).normalize!; c, s = Math.cos(ang), Math.sin(ang); a = u.to_a; p = p.to_a
      k = [[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]
      r = (0..2).map { |i| (0..2).map { |j| (i == j ? c : 0) + s * k[i][j] + (1 - c) * a[i] * a[j] } }
      new((0..2).map { |i| r[i] + [p[i] - (0..2).inject(0) { |q, j| q + r[i][j] * p[j] }] })
    end
    def self.axes(o, x, y, z = nil); x = Vector3d.new(x); y = Vector3d.new(y); z = z ? Vector3d.new(z) : x.cross(y); o = o.to_a
      new((0..2).map { |i| [x[i], y[i], z[i], o[i].to_f] }); end
    def *(o)
      return o.transform(self) if o.is_a?(Point3d)
      Transformation.new((0..2).map { |i| (0..3).map { |j| (0..2).inject(j == 3 ? m[i][3] : 0) { |q, k| q + m[i][k] * o.m[k][j] } } })
    end
    def apply(p); a = p.to_a; Point3d.new(*(0..2).map { |i| m[i][0] * a[0] + m[i][1] * a[1] + m[i][2] * a[2] + m[i][3] }); end
    def origin; Point3d.new(m[0][3], m[1][3], m[2][3]); end
  end
  class BoundingBox
    attr_reader :min, :max
    def add(*q)
      q.flatten.each do |p|
        (add(p.min, p.max) unless p.empty?; next) if p.is_a?(BoundingBox)
        a = p.to_a
        @min = Point3d.new(*(@min ? @min.to_a.zip(a).map(&:min) : a)); @max = Point3d.new(*(@max ? @max.to_a.zip(a).map(&:max) : a))
      end
      self
    end
    def empty?; @min.nil?; end
    def corner(i); Point3d.new(i & 1 == 0 ? min.x : max.x, i & 2 == 0 ? min.y : max.y, i & 4 == 0 ? min.z : max.z); end
    def center; Point3d.new(*min.to_a.zip(max.to_a).map { |a, b| (a + b) / 2 }); end
    def diagonal; empty? ? 0 : min.distance(max); end
    def width; max.x - min.x; end
    def height; max.y - min.y; end
    def depth; max.z - min.z; end
  end
  class PolygonMesh
    attr_reader :pts, :polys
    def initialize(*_); @pts = []; @polys = []; end
    def add_point(p); @pts << p.to_a.map(&:to_f); @pts.size; end
    def add_polygon(*i); @polys << i.flatten; end
  end
end

module Sketchup
  class Color
    attr_reader :rgb
    def initialize(*a); @rgb = a.flatten; end
  end
  class Entity
    attr_accessor :layer, :name, :material, :back_material, :hidden, :visible, :parent_ents, :soft, :smooth
    def attrs; @attrs ||= {}; end
    def set_attribute(d, k, v); (attrs[d] ||= {})[k] = v; end
    def get_attribute(d, k, default = nil); (attrs[d] || {}).fetch(k, default); end
    def valid?; !@dead; end
    def erase!; @dead = true; parent_ents.delete(self) if parent_ents; end
    def visible?; !hidden && (layer.nil? || layer.visible?); end
  end
  class Edge < Entity
    attr_reader :a, :b
    attr_accessor :faces                              # set by add_circle: the face it split off
    def initialize(a, b); @a, @b, @faces = a, b, []; end
    def bounds; Geom::BoundingBox.new.add(a, b); end
  end
  class Face < Entity
    attr_accessor :loop, :holes, :vec, :path
    def initialize(l); @loop = l.map(&:to_a); @holes = []; end
    def normal
      n = [0.0, 0, 0]
      loop.each_with_index { |p, i| q = loop[(i + 1) % loop.size]; 3.times { |k| j, l = (k + 1) % 3, (k + 2) % 3; n[k] += (p[j] - q[j]) * (p[l] + q[l]) } }
      v = Geom::Vector3d.new(*n); v.length == 0 ? v : v.normalize!
    end
    def area
      s = [0.0, 0, 0]; o = loop[0]
      loop.each_cons(2) { |p, q| u = 3.times.map { |k| p[k] - o[k] }; w = 3.times.map { |k| q[k] - o[k] }; 3.times { |k| j, l = (k + 1) % 3, (k + 2) % 3; s[k] += u[j] * w[l] - u[l] * w[j] } }
      Math.sqrt(s.map { |q| q * q }.inject(:+)) / 2
    end
    def reverse!; @loop = loop.reverse; self; end
    def pushpull(d, *_); n = normal; @vec = [n.x * d, n.y * d, n.z * d]; end
    def followme(*e); @path = e.flatten.map { |q| [q.a.to_a, q.b.to_a] }; end
    def bounds; b = Geom::BoundingBox.new.add(*loop.map { |p| Geom::Point3d.new(*p) }); b.add(*loop.map { |p| Geom::Point3d.new(*p.zip(vec).map { |u, v| u + v }) }) if vec
      (path || []).each { |a, z| b.add(Geom::Point3d.new(*a), Geom::Point3d.new(*z)) }; b; end
    def edges; loop.each_with_index.map { |p, i| Edge.new(Geom::Point3d.new(*p), Geom::Point3d.new(*loop[(i + 1) % loop.size])) }; end
  end
  class Text < Entity
    attr_reader :text, :point, :vector
    def initialize(t, p, v); @text, @point, @vector = t, p, v; end
    def bounds; Geom::BoundingBox.new.add(point); end
  end
  class SectionPlane < Entity; end
  class ConstructionPoint < Entity; end
  class ConstructionLine < Entity; end

  class Entities
    include Enumerable
    attr_reader :list, :meshes, :defn
    def initialize(defn = nil); @list = []; @meshes = []; @defn = defn; end
    def each(&b); @list.dup.each(&b); end
    def to_a; @list.dup; end
    def [](i); @list[i]; end
    def length; @list.length; end
    alias_method :size, :length
    def put(e); e.parent_ents = @list; @list << e; e; end
    def pt(p); p.is_a?(Geom::Point3d) ? p : Geom::Point3d.new(*p.to_a); end
    def add_group(*_); g = Group.new(ComponentDefinition.new("Group")); put(g); g; end
    def add_instance(d, t); put(ComponentInstance.new(d, t)); end
    def add_face(*q)
      q = q.flatten(1) if q.size == 1 && q[0].is_a?(Array) && !q[0][0].is_a?(Numeric)
      pts = q[0].is_a?(Edge) ? q.map(&:a) : q.map { |p| pt(p) }
      put(Face.new(pts))
    end
    def ring(c, n, r, seg, x0 = nil, a0 = 0, a1 = 2 * Math::PI)
      c = pt(c); n = Geom::Vector3d.new(n).normalize!
      x = x0 ? Geom::Vector3d.new(x0).normalize! : (n.x.abs < 0.9 ? Geom::Vector3d.new(1, 0, 0) : Geom::Vector3d.new(0, 1, 0)).cross(n).normalize!
      y = n.cross(x)
      (0..seg).map { |i| a = a0 + (a1 - a0) * i / seg; Geom::Point3d.new(*3.times.map { |k| c[k] + r * (Math.cos(a) * x[k] + Math.sin(a) * y[k]) }) }
    end
    def add_circle(c, n, r, seg = 24)
      e = ring(c, n, r, seg).each_cons(2).map { |a, b| put(Edge.new(a, b)) }
      if (f = grep(Face).max_by { |q| q.bounds.diagonal })        # a circle drawn on a face splits off an inner face
        f.holes << e.map { |q| q.a.to_a }; inner = put(Face.new(e.map(&:a))); e.each { |q| q.faces = [inner] }
      end
      e
    end
    def add_ngon(c, n, r, seg = 6); add_circle(c, n, r, seg); end
    def add_arc(c, x, n, r, a0, a1, seg = 12); ring(c, n, r, seg, x, a0, a1).each_cons(2).map { |a, b| put(Edge.new(a, b)) }; end
    def add_line(a, b); put(Edge.new(pt(a), pt(b))); end
    def add_edges(*p); p = p[0] if p.size == 1; p.each_cons(2).map { |a, b| add_line(a, b) }; end
    alias_method :add_curve, :add_edges
    def add_faces_from_mesh(m, *_); @meshes << m; m.polys.each { |q| put(Face.new(q.map { |i| m.pts[i.abs - 1] })) }; true; end
    def add_text(t, p, v = nil); put(Text.new(t, pt(p), v && Geom::Vector3d.new(v))); end
    def erase_entities(*e); e.flatten.each(&:erase!); end
    def transform_entities(t, *e); e.flatten.each { |q| q.transformation = t * q.transformation if q.respond_to?(:transformation) }; end
  end
  class ComponentDefinition < Entity
    attr_reader :entities
    def initialize(n); @name = n; @entities = Entities.new(self); end
    def bounds
      b = Geom::BoundingBox.new
      entities.each { |e| next if e.is_a?(Text); q = e.bounds; b.add(q) if q && !q.empty? }
      b
    end
    def instances; []; end
  end
  class ComponentInstance < Entity
    attr_accessor :definition, :transformation, :solid
    def initialize(d, t = Geom::Transformation.new); @definition = d; @transformation = t.is_a?(Geom::Transformation) ? t : Geom::Transformation.new(t); @name = ""; end
    def entities; definition.entities; end
    def transform!(t); self.transformation = t * transformation; end
    def bounds
      d = definition.bounds; b = Geom::BoundingBox.new
      8.times { |i| b.add(d.corner(i).transform(transformation)) } unless d.empty?
      b
    end
  end
  class Group < ComponentInstance; end

  class Layer
    attr_accessor :name, :visible, :line_style, :color
    def initialize(n); @name = n; @visible = true; end
    def visible?; @visible; end
  end
  class Material
    attr_accessor :name, :color, :alpha
    def initialize(n); @name = n; @alpha = 1.0; end
  end
  class Table
    include Enumerable
    def initialize(&mk); @mk = mk; @h = {}; end
    def add(n); @h[n] ||= @mk.call(n); end
    def [](i); i.is_a?(Integer) ? @h.values[i] : @h[i]; end
    def each(&b); @h.values.each(&b); end
    def to_a; @h.values; end
    def count(*a, &b); a.empty? && !b ? @h.size : super; end
    def length; @h.size; end
    def remove(l, _ = false); @h.delete(l.name); end
    def purge_unused; end
  end
  class Definitions < Table
    def add(n); d = ComponentDefinition.new(n); k = n; i = 0; k = "#{n}##{i += 1}" while @h[k]; @h[k] = d; end
    def each(&b); super; $model.entities.walk_groups { |g| b.call(g.definition) }; end
  end
  class Camera
    attr_accessor :eye, :target, :up, :perspective, :fov, :height
    def initialize(e, t, u, persp = true, fov = 35.0); @eye, @target, @up, @perspective, @fov = Geom::Point3d.new(e), Geom::Point3d.new(t), Geom::Vector3d.new(u), persp, fov; end
    def copy; c = dup; c; end
  end
  class Page
    attr_accessor :name, :use_camera, :use_hidden_layers, :transition_time, :delay_time, :data, :description
  end
  class Pages < Table
    attr_accessor :selected_page
    def add(n, *_)
      p = Page.new; p.name = n; v = $model.active_view; c = v.camera
      p.data = { on: $model.layers.select(&:visible).map(&:name), eye: c.eye.to_a, at: c.target.to_a, up: c.up.to_a, persp: c.perspective, fov: c.fov, height: c.height, fit: v.fit, zoom: v.k }
      @h[n] = p
    end
    def erase(p); @h.delete(p.name); end
    def each(&b); @h.values.each(&b); end
  end
  class View
    attr_reader :camera, :fit, :k
    def initialize; @k = 1.0; self.camera = Camera.new([0, 0, 0], [0, 1, 0], [0, 0, 1]); end
    def camera=(c); @camera = c.is_a?(Array) ? c[0] : c; @fit = nil; @k = 1.0; end
    def zoom_extents; @fit = "all"; @k = 1.0; end
    def zoom(q); q.is_a?(Numeric) ? @k *= q : (@fit = [q].flatten.map { |e| e.name }; @k = 1.0); self; end
    def invalidate; end
    def refresh; end
  end
  class Model < Entity
    attr_accessor :description
    attr_reader :entities, :definitions, :layers, :materials, :pages, :active_view, :options, :rendering_options, :line_styles, :selection
    def initialize
      $model = self; @entities = Entities.new; @definitions = Definitions.new; @layers = Table.new { |n| Layer.new(n) }; @layers.add("Layer0")
      @materials = Table.new { |n| Material.new(n) }; @pages = Pages.new; @active_view = View.new; @options = Hash.new { |h, k| h[k] = {} }; @rendering_options = {}
      @line_styles = Hash.new { |h, k| h[k] = k }; @name = ""; @selection = []
    end
    def active_entities; @entities; end
    def title; name; end
    def start_operation(*_); end
    def commit_operation; end
    def bounds; b = Geom::BoundingBox.new; entities.each { |e| q = e.bounds; b.add(q) if q && !q.empty? }; b; end
    # straight-down ray against part boxes: the only use the scripts make of it
    def raytest(ray, _ = true)
      o = ray[0]; best = nil
      down = lambda do |ents, t, path|
        ents.each do |e|
          next unless e.is_a?(ComponentInstance) && e.visible?
          t2 = t * e.transformation; b = Geom::BoundingBox.new; d = e.definition.bounds; next if d.empty?
          8.times { |i| b.add(d.corner(i).transform(t2)) }
          next if o.x < b.min.x || o.x > b.max.x || o.y < b.min.y || o.y > b.max.y || b.min.z > o.z
          if e.entities.any? { |k| k.is_a?(ComponentInstance) } then down.call(e.entities, t2, path + [e])
          elsif b.max.z <= o.z && (best.nil? || b.max.z > best[0].z) then best = [Geom::Point3d.new(o.x, o.y, b.max.z), path + [e]] end
        end
      end
      down.call(entities, Geom::Transformation.new, []); best
    end
  end
  class Entities
    def walk_groups(&b); each { |e| next unless e.is_a?(ComponentInstance); b.call(e) if e.is_a?(Group); e.entities.walk_groups(&b) if e.is_a?(Group) }; end
  end
  def self.active_model; $model; end
end
X_AXIS, Y_AXIS, Z_AXIS = Geom::Vector3d.new(1, 0, 0), Geom::Vector3d.new(0, 1, 0), Geom::Vector3d.new(0, 0, 1)
ORIGIN = Geom::Point3d.new(0, 0, 0)

Sketchup::Model.new
src = File.read(ARGV[0], encoding: "utf-8").gsub(/^\s*\#@b3d:(\d+)$/) { "grp.solid = #{$1}" }
result = TOPLEVEL_BINDING.eval(src, ARGV[0])

def dump(e, out, parent)
  da = e.attrs["dynamic_attributes"] || e.definition.attrs["dynamic_attributes"] || {}
  kids = e.entities.grep(Sketchup::ComponentInstance)
  n = { name: e.name, defn: e.definition.name, parent: parent, T: e.transformation.m, tag: e.layer ? e.layer.name : "Layer0", hidden: !!e.hidden }
  n[:dc] = (e.definition.attrs["dynamic_attributes"] || {}).merge(da) unless da.empty?
  if kids.empty?
    n[:solid] = e.solid
    b = e.definition.bounds; n[:box] = [b.min.to_a, b.max.to_a] unless b.empty?
    m = e.material; n[:rgb], n[:alpha] = m.color.rgb, m.alpha if m && m.color
    if e.solid.nil?
      n[:faces] = e.entities.grep(Sketchup::Face).map { |f| { loop: f.loop, holes: f.holes, vec: f.vec, path: f.path } }
      n[:edges] = e.entities.grep(Sketchup::Edge).map { |q| [q.a.to_a, q.b.to_a, q.layer && q.layer.name] }
    end
  end
  out << n; k = out.size - 1
  kids.each { |c| dump(c, out, k) }
end
nodes = []
$model.entities.grep(Sketchup::ComponentInstance).each { |e| dump(e, nodes, nil) }
labels = $model.entities.grep(Sketchup::Text).map { |q| { text: q.text, at: q.point.to_a, vec: q.vector && q.vector.to_a, tag: q.layer ? q.layer.name : "Layer0" } }
File.write(ARGV[1], JSON.generate(name: $model.name, nodes: nodes, labels: labels, tags: $model.layers.map(&:name), scenes: $model.pages.map { |p| { name: p.name }.merge(p.data) }))
puts "#{File.basename(ARGV[0])}: #{nodes.size} nodes, #{nodes.count { |n| n[:solid] }} solids, #{nodes.count { |n| n[:faces] }} hand-drawn, #{labels.size} labels, #{$model.pages.length} scenes"
